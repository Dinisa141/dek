# -*- coding: utf-8 -*-
"""Работа с базой данных SQLite для магазина «ЧитайГород»."""

import os
import sqlite3
from datetime import datetime

import openpyxl

# Путь к файлу БД (рядом со скриптами)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "shop.db")
IMPORT_DIR = os.path.join(BASE_DIR, "resources", "import")


def get_connection():
    """Подключение к SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn):
    """Создание таблиц, если их ещё нет."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS pickup_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            unit TEXT,
            price REAL NOT NULL,
            supplier TEXT,
            manufacturer TEXT,
            category TEXT,
            discount REAL DEFAULT 0,
            quantity INTEGER DEFAULT 0,
            description TEXT,
            photo TEXT
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_date TEXT,
            delivery_date TEXT,
            pickup_point_id INTEGER,
            client_name TEXT,
            pickup_code INTEGER,
            status TEXT,
            articles_text TEXT,
            FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id)
        );
        """
    )
    conn.commit()


def _parse_date(value):
    """Преобразование даты из Excel в строку."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime("%d.%m.%Y")
    return str(value).strip()


def _find_xlsx(part_name):
    """Поиск xlsx-файла по части имени (на случай проблем с кодировкой)."""
    for name in os.listdir(IMPORT_DIR):
        if name.endswith(".xlsx") and part_name.lower() in name.lower():
            return os.path.join(IMPORT_DIR, name)
    raise FileNotFoundError(f"Не найден файл: {part_name}")


def import_data(conn):
    """Импорт данных из Excel-файлов (только если таблицы пустые)."""
    cur = conn.cursor()
    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
        return

    # --- Пользователи ---
    wb = openpyxl.load_workbook(os.path.join(IMPORT_DIR, "user_import.xlsx"), read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    wb.close()
    for row in rows:
        if not row or not row[2]:
            continue
        cur.execute(
            "INSERT INTO users (role, full_name, login, password) VALUES (?, ?, ?, ?)",
            (row[0], row[1], row[2], row[3]),
        )

    # --- Пункты выдачи ---
    wb = openpyxl.load_workbook(_find_xlsx("выда"), read_only=True)
    ws = wb.active
    for row in ws.iter_rows(min_row=1, values_only=True):
        if row and row[0]:
            cur.execute("INSERT INTO pickup_points (address) VALUES (?)", (row[0],))
    wb.close()

    # --- Товары ---
    wb = openpyxl.load_workbook(os.path.join(IMPORT_DIR, "Tovar.xlsx"), read_only=True)
    ws = wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        cur.execute(
            """INSERT INTO products
               (article, name, unit, price, supplier, manufacturer, category,
                discount, quantity, description, photo)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                row[0],
                row[1],
                row[2],
                row[3],
                row[4],
                row[5],
                row[6],
                row[7] or 0,
                row[8] or 0,
                row[9] or "",
                row[10] or "",
            ),
        )
    wb.close()

    # --- Заказы ---
    wb = openpyxl.load_workbook(_find_xlsx("аказ"), read_only=True)
    ws = wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        cur.execute(
            """INSERT INTO orders
               (id, order_date, delivery_date, pickup_point_id, client_name,
                pickup_code, status, articles_text)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                row[0],
                _parse_date(row[2]),
                _parse_date(row[3]),
                row[4],
                row[5],
                row[6],
                (row[7] or "").strip(),
                row[1] or "",
            ),
        )
    wb.close()

    conn.commit()


def init_db():
    """Инициализация БД при первом запуске."""
    conn = get_connection()
    create_tables(conn)
    import_data(conn)
    conn.close()


# --- Запросы для приложения ---

def check_login(login, password):
    """Проверка логина и пароля. Возвращает dict пользователя или None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE login = ? AND password = ?",
        (login.strip(), password.strip()),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_products(search="", category="", supplier="", sort_by="name"):
    """Список товаров с поиском, фильтрами и сортировкой."""
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if search:
        query += " AND (name LIKE ? OR article LIKE ? OR description LIKE ?)"
        s = f"%{search}%"
        params.extend([s, s, s])
    if category and category != "Все":
        query += " AND category = ?"
        params.append(category)
    if supplier and supplier != "Все":
        query += " AND supplier = ?"
        params.append(supplier)

    sort_map = {
        "Наименование": "name",
        "Цена": "price",
        "Количество": "quantity",
        "Скидка": "discount",
    }
    col = sort_map.get(sort_by, "name")
    query += f" ORDER BY {col}"

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_categories():
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT category FROM products WHERE category IS NOT NULL ORDER BY category"
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


def get_suppliers():
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT supplier FROM products WHERE supplier IS NOT NULL ORDER BY supplier"
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


def add_product(data):
    conn = get_connection()
    conn.execute(
        """INSERT INTO products
           (article, name, unit, price, supplier, manufacturer, category,
            discount, quantity, description, photo)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["article"],
            data["name"],
            data["unit"],
            data["price"],
            data["supplier"],
            data["manufacturer"],
            data["category"],
            data["discount"],
            data["quantity"],
            data["description"],
            data["photo"],
        ),
    )
    conn.commit()
    conn.close()


def update_product(product_id, data):
    conn = get_connection()
    conn.execute(
        """UPDATE products SET article=?, name=?, unit=?, price=?, supplier=?,
           manufacturer=?, category=?, discount=?, quantity=?, description=?, photo=?
           WHERE id=?""",
        (
            data["article"],
            data["name"],
            data["unit"],
            data["price"],
            data["supplier"],
            data["manufacturer"],
            data["category"],
            data["discount"],
            data["quantity"],
            data["description"],
            data["photo"],
            product_id,
        ),
    )
    conn.commit()
    conn.close()


def delete_product(product_id):
    conn = get_connection()
    conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()


def get_orders():
    conn = get_connection()
    rows = conn.execute(
        """SELECT o.*, p.address AS pickup_address
           FROM orders o
           LEFT JOIN pickup_points p ON p.id = o.pickup_point_id
           ORDER BY o.id"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_pickup_points():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM pickup_points ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_order(data):
    conn = get_connection()
    conn.execute(
        """INSERT INTO orders
           (order_date, delivery_date, pickup_point_id, client_name,
            pickup_code, status, articles_text)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            data["order_date"],
            data["delivery_date"],
            data["pickup_point_id"],
            data["client_name"],
            data["pickup_code"],
            data["status"],
            data["articles_text"],
        ),
    )
    conn.commit()
    conn.close()


def update_order(order_id, data):
    conn = get_connection()
    conn.execute(
        """UPDATE orders SET order_date=?, delivery_date=?, pickup_point_id=?,
           client_name=?, pickup_code=?, status=?, articles_text=?
           WHERE id=?""",
        (
            data["order_date"],
            data["delivery_date"],
            data["pickup_point_id"],
            data["client_name"],
            data["pickup_code"],
            data["status"],
            data["articles_text"],
            order_id,
        ),
    )
    conn.commit()
    conn.close()


def delete_order(order_id):
    conn = get_connection()
    conn.execute("DELETE FROM orders WHERE id=?", (order_id,))
    conn.commit()
    conn.close()
