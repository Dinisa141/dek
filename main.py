# -*- coding: utf-8 -*-
"""
ООО «ЧитайГород» — информационная система магазина книг.
Модуль 1: авторизация, роли, товары, заказы.
Модуль 2: стили (Comic Sans MS, цвета, логотип, иконка).
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import Image, ImageTk

import db

# --- Цвета из руководства по стилю (Модуль 2) ---
COLOR_MAIN = "#FFFFFF"       # основной фон
COLOR_SECOND = "#ABCFCE"     # дополнительный фон
COLOR_ACCENT = "#546F94"     # акцент (кнопки)
COLOR_DISCOUNT = "#23E1EF"   # фон при скидке > 25%

FONT = ("Comic Sans MS", 11)
FONT_BOLD = ("Comic Sans MS", 11, "bold")
FONT_TITLE = ("Comic Sans MS", 14, "bold")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "resources", "import", "picture.png")
ICON_PATH = os.path.join(BASE_DIR, "resources", "import", "icon.ico")
PHOTOS_DIR = os.path.join(BASE_DIR, "resources", "import")


def final_price(price, discount):
    """Цена со скидкой."""
    return round(price * (100 - discount) / 100, 2)


class LoginWindow(tk.Tk):
    """Окно входа — первое при запуске приложения."""

    def __init__(self):
        super().__init__()
        self.title("ЧитайГород — Вход")
        self.configure(bg=COLOR_MAIN)
        self.geometry("420x320")
        self.resizable(False, False)
        self._set_icon()
        self.user = None
        self.role = "guest"

        # Заголовок формы (требование Модуля 2)
        tk.Label(self, text="Авторизация", font=FONT_TITLE, bg=COLOR_MAIN).pack(pady=15)

        frame = tk.Frame(self, bg=COLOR_SECOND, padx=20, pady=20)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Логин:", font=FONT, bg=COLOR_SECOND).grid(row=0, column=0, sticky="w")
        self.login_entry = tk.Entry(frame, font=FONT, width=30)
        self.login_entry.grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Пароль:", font=FONT, bg=COLOR_SECOND).grid(row=1, column=0, sticky="w")
        self.pass_entry = tk.Entry(frame, font=FONT, width=30, show="*")
        self.pass_entry.grid(row=1, column=1, pady=5)

        btn_frame = tk.Frame(self, bg=COLOR_MAIN)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame, text="Войти", font=FONT, bg=COLOR_ACCENT, fg="white",
            width=12, command=self.do_login
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame, text="Войти как гость", font=FONT, bg=COLOR_SECOND,
            width=16, command=self.enter_as_guest
        ).pack(side="left", padx=5)

        self.bind("<Return>", lambda e: self.do_login())

    def _set_icon(self):
        """Иконка приложения (Модуль 2)."""
        if os.path.exists(ICON_PATH):
            try:
                self.iconbitmap(ICON_PATH)
            except tk.TclError:
                pass

    def do_login(self):
        """Проверка логина и пароля из БД."""
        login = self.login_entry.get()
        password = self.pass_entry.get()
        user = db.check_login(login, password)
        if user:
            self.user = user
            self.role = user["role"]
            self.open_main()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

    def enter_as_guest(self):
        """Гость — только просмотр товаров без фильтров."""
        self.user = None
        self.role = "guest"
        self.open_main()

    def open_main(self):
        self.withdraw()
        MainWindow(self)


class MainWindow(tk.Toplevel):
    """Главная форма после входа."""

    def __init__(self, login_window):
        super().__init__(login_window)
        self.login_window = login_window
        self.user = login_window.user
        self.role = login_window.role

        self.title("ЧитайГород — Главная")
        self.configure(bg=COLOR_MAIN)
        self.geometry("1100x700")
        self._set_icon()

        # Верхняя панель с логотипом (Модуль 2)
        top = tk.Frame(self, bg=COLOR_SECOND, pady=8)
        top.pack(fill="x")

        if os.path.exists(LOGO_PATH):
            img = Image.open(LOGO_PATH)
            img.thumbnail((120, 80), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(img)
            tk.Label(top, image=self.logo_img, bg=COLOR_SECOND).pack(side="left", padx=10)

        tk.Label(
            top, text="ООО «ЧитайГород»", font=FONT_TITLE, bg=COLOR_SECOND
        ).pack(side="left", padx=10)

        role_text = self.role if self.role != "guest" else "Гость"
        if self.user:
            role_text = f'{self.user["full_name"]} ({self.user["role"]})'
        tk.Label(top, text=role_text, font=FONT, bg=COLOR_SECOND).pack(side="right", padx=15)

        # Кнопки навигации
        nav = tk.Frame(self, bg=COLOR_MAIN, pady=5)
        nav.pack(fill="x")

        tk.Button(
            nav, text="Товары", font=FONT, bg=COLOR_ACCENT, fg="white",
            command=self.show_products
        ).pack(side="left", padx=10)

        # Заказы — менеджер и администратор
        if self.role in ("Менеджер", "Администратор"):
            tk.Button(
                nav, text="Заказы", font=FONT, bg=COLOR_ACCENT, fg="white",
                command=self.show_orders
            ).pack(side="left", padx=5)

        tk.Button(
            nav, text="Выход", font=FONT, bg=COLOR_SECOND,
            command=self.logout
        ).pack(side="right", padx=10)

        self.content = tk.Frame(self, bg=COLOR_MAIN)
        self.content.pack(fill="both", expand=True)

        self.protocol("WM_DELETE_WINDOW", self.logout)
        self.show_products()

    def _set_icon(self):
        if os.path.exists(ICON_PATH):
            try:
                self.iconbitmap(ICON_PATH)
            except tk.TclError:
                pass

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_products(self):
        self.clear_content()
        ProductsFrame(self.content, self.role, self)

    def show_orders(self):
        self.clear_content()
        OrdersFrame(self.content, self.role, self)

    def logout(self):
        self.destroy()
        self.login_window.deiconify()
        self.login_window.login_entry.delete(0, tk.END)
        self.login_window.pass_entry.delete(0, tk.END)


class ProductsFrame(tk.Frame):
    """Список товаров."""

    def __init__(self, parent, role, main_window):
        super().__init__(parent, bg=COLOR_MAIN)
        self.pack(fill="both", expand=True)
        self.role = role
        self.main_window = main_window
        self.photo_cache = {}

        # Заголовок формы
        tk.Label(self, text="Каталог товаров", font=FONT_TITLE, bg=COLOR_MAIN).pack(pady=5)

        # Фильтры — только менеджер и администратор (Модуль 1)
        self.can_filter = role in ("Менеджер", "Администратор")
        if self.can_filter:
            self._build_filters()

        # Кнопки CRUD — только администратор
        if role == "Администратор":
            crud = tk.Frame(self, bg=COLOR_MAIN)
            crud.pack(fill="x", padx=10, pady=5)
            tk.Button(crud, text="Добавить", font=FONT, bg=COLOR_ACCENT, fg="white",
                      command=self.add_product).pack(side="left", padx=3)
            tk.Button(crud, text="Изменить", font=FONT, bg=COLOR_ACCENT, fg="white",
                      command=self.edit_product).pack(side="left", padx=3)
            tk.Button(crud, text="Удалить", font=FONT, bg=COLOR_ACCENT, fg="white",
                      command=self.delete_product).pack(side="left", padx=3)

        # Область прокрутки для карточек товаров
        container = tk.Frame(self, bg=COLOR_MAIN)
        container.pack(fill="both", expand=True, padx=10, pady=5)

        self.canvas = tk.Canvas(container, bg=COLOR_MAIN, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.cards_frame = tk.Frame(self.canvas, bg=COLOR_MAIN)

        self.cards_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.selected_product = None
        self.load_products()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _build_filters(self):
        """Поиск, фильтрация и сортировка."""
        f = tk.Frame(self, bg=COLOR_SECOND, padx=10, pady=8)
        f.pack(fill="x", padx=10, pady=5)

        tk.Label(f, text="Поиск:", font=FONT, bg=COLOR_SECOND).grid(row=0, column=0, padx=3)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.load_products())
        tk.Entry(f, textvariable=self.search_var, font=FONT, width=20).grid(row=0, column=1, padx=3)

        tk.Label(f, text="Категория:", font=FONT, bg=COLOR_SECOND).grid(row=0, column=2, padx=3)
        self.category_var = tk.StringVar(value="Все")
        cat_cb = ttk.Combobox(f, textvariable=self.category_var, font=FONT, width=22, state="readonly")
        cat_cb["values"] = ["Все"] + db.get_categories()
        cat_cb.grid(row=0, column=3, padx=3)
        cat_cb.bind("<<ComboboxSelected>>", lambda e: self.load_products())

        tk.Label(f, text="Поставщик:", font=FONT, bg=COLOR_SECOND).grid(row=0, column=4, padx=3)
        self.supplier_var = tk.StringVar(value="Все")
        sup_cb = ttk.Combobox(f, textvariable=self.supplier_var, font=FONT, width=18, state="readonly")
        sup_cb["values"] = ["Все"] + db.get_suppliers()
        sup_cb.grid(row=0, column=5, padx=3)
        sup_cb.bind("<<ComboboxSelected>>", lambda e: self.load_products())

        tk.Label(f, text="Сортировка:", font=FONT, bg=COLOR_SECOND).grid(row=0, column=6, padx=3)
        self.sort_var = tk.StringVar(value="Наименование")
        sort_cb = ttk.Combobox(
            f, textvariable=self.sort_var, font=FONT, width=14, state="readonly",
            values=["Наименование", "Цена", "Количество", "Скидка"]
        )
        sort_cb.grid(row=0, column=7, padx=3)
        sort_cb.bind("<<ComboboxSelected>>", lambda e: self.load_products())

    def _get_filter_params(self):
        if not self.can_filter:
            return "", "Все", "Все", "Наименование"
        return (
            self.search_var.get(),
            self.category_var.get(),
            self.supplier_var.get(),
            self.sort_var.get(),
        )

    def load_products(self):
        """Загрузка и отображение товаров."""
        for w in self.cards_frame.winfo_children():
            w.destroy()

        search, category, supplier, sort_by = self._get_filter_params()
        products = db.get_products(search, category, supplier, sort_by)

        for i, p in enumerate(products):
            self._create_card(p, i)

    def _create_card(self, product, index):
        """Карточка одного товара."""
        discount = product["discount"] or 0
        # Фон карточки: скидка > 25% — особый цвет (Модуль 2)
        bg = COLOR_DISCOUNT if discount > 25 else COLOR_MAIN
        border = COLOR_SECOND

        card = tk.Frame(self.cards_frame, bg=border, padx=2, pady=2)
        card.grid(row=index // 2, column=index % 2, padx=8, pady=8, sticky="nsew")

        inner = tk.Frame(card, bg=bg, padx=8, pady=8)
        inner.pack(fill="both", expand=True)

        # Фото товара
        photo_name = product["photo"] or ""
        photo_path = os.path.join(PHOTOS_DIR, photo_name) if photo_name else ""
        if photo_path and os.path.exists(photo_path):
            img = Image.open(photo_path)
            img.thumbnail((100, 100), Image.Resampling.LANCZOS)
            tk_img = ImageTk.PhotoImage(img)
            self.photo_cache[product["id"]] = tk_img
            tk.Label(inner, image=tk_img, bg=bg).pack(side="left", padx=5)
        else:
            tk.Label(inner, text="Нет фото", font=FONT, bg=bg, width=12).pack(side="left")

        info = tk.Frame(inner, bg=bg)
        info.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(
            info,
            text=f'{product["category"]} | {product["article"]}',
            font=FONT, bg=bg, anchor="w"
        ).pack(fill="x")
        tk.Label(
            info, text=product["name"], font=FONT_BOLD, bg=bg, anchor="w", wraplength=350
        ).pack(fill="x")

        desc = product["description"] or ""
        if len(desc) > 120:
            desc = desc[:120] + "..."
        tk.Label(info, text=desc, font=FONT, bg=bg, anchor="w", wraplength=350).pack(fill="x")

        tk.Label(
            info,
            text=f'Производитель: {product["manufacturer"]} | Поставщик: {product["supplier"]}',
            font=FONT, bg=bg, anchor="w"
        ).pack(fill="x")
        tk.Label(
            info, text=f'На складе: {product["quantity"]} {product["unit"]}',
            font=FONT, bg=bg, anchor="w"
        ).pack(fill="x")

        # Цена со скидкой
        price_frame = tk.Frame(info, bg=bg)
        price_frame.pack(fill="x", pady=3)
        if discount > 0:
            old = tk.Label(
                price_frame, text=f'{product["price"]:.2f} ₽',
                font=FONT, bg=bg, fg="gray"
            )
            old.pack(side="left")
            old.config(font=(FONT[0], FONT[1], "overstrike"))
            tk.Label(
                price_frame,
                text=f'  {final_price(product["price"], discount):.2f} ₽  (-{discount}%)',
                font=FONT_BOLD, bg=bg, fg="red"
            ).pack(side="left")
        else:
            tk.Label(
                price_frame, text=f'{product["price"]:.2f} ₽',
                font=FONT_BOLD, bg=bg
            ).pack(side="left")

        # Выбор карточки (для администратора)
        if self.role == "Администратор":
            def select_prod(prod=product, c=card):
                self.selected_product = prod
                for child in self.cards_frame.winfo_children():
                    child.config(bg=COLOR_SECOND)
                c.config(bg=COLOR_ACCENT)

            inner.bind("<Button-1>", lambda e, fn=select_prod: fn())
            for child in inner.winfo_children():
                child.bind("<Button-1>", lambda e, fn=select_prod: fn())
                for sub in child.winfo_children():
                    sub.bind("<Button-1>", lambda e, fn=select_prod: fn())

    def add_product(self):
        ProductDialog(self, "Добавить товар", callback=self.load_products)

    def edit_product(self):
        if not self.selected_product:
            messagebox.showwarning("Внимание", "Выберите товар (клик по карточке)")
            return
        ProductDialog(
            self, "Изменить товар",
            product=self.selected_product,
            callback=self.load_products
        )

    def delete_product(self):
        if not self.selected_product:
            messagebox.showwarning("Внимание", "Выберите товар")
            return
        if messagebox.askyesno("Удаление", "Удалить выбранный товар?"):
            db.delete_product(self.selected_product["id"])
            self.selected_product = None
            self.load_products()


class ProductDialog(tk.Toplevel):
    """Диалог добавления / редактирования товара."""

    FIELDS = [
        ("article", "Артикул"),
        ("name", "Наименование"),
        ("unit", "Ед. изм."),
        ("price", "Цена"),
        ("supplier", "Поставщик"),
        ("manufacturer", "Производитель"),
        ("category", "Категория"),
        ("discount", "Скидка %"),
        ("quantity", "Кол-во"),
        ("description", "Описание"),
        ("photo", "Фото (имя файла)"),
    ]

    def __init__(self, parent, title, product=None, callback=None):
        super().__init__(parent)
        self.product = product
        self.callback = callback
        self.title(title)
        self.configure(bg=COLOR_MAIN)
        self.geometry("450x480")
        self.resizable(False, False)

        tk.Label(self, text=title, font=FONT_TITLE, bg=COLOR_MAIN).pack(pady=8)

        form = tk.Frame(self, bg=COLOR_SECOND, padx=15, pady=10)
        form.pack(fill="both", expand=True, padx=15)

        self.entries = {}
        for i, (key, label) in enumerate(self.FIELDS):
            tk.Label(form, text=label + ":", font=FONT, bg=COLOR_SECOND).grid(
                row=i, column=0, sticky="w", pady=3
            )
            entry = tk.Entry(form, font=FONT, width=32)
            entry.grid(row=i, column=1, pady=3)
            if product and product.get(key) is not None:
                entry.insert(0, str(product[key]))
            self.entries[key] = entry

        tk.Button(
            self, text="Сохранить", font=FONT, bg=COLOR_ACCENT, fg="white",
            command=self.save
        ).pack(pady=10)

    def save(self):
        try:
            data = {k: e.get().strip() for k, e in self.entries.items()}
            data["price"] = float(data["price"].replace(",", "."))
            data["discount"] = float(data["discount"].replace(",", ".") or 0)
            data["quantity"] = int(data["quantity"] or 0)
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте числовые поля (цена, скидка, кол-во)")
            return

        if not data["article"] or not data["name"]:
            messagebox.showerror("Ошибка", "Артикул и наименование обязательны")
            return

        try:
            if self.product:
                db.update_product(self.product["id"], data)
            else:
                db.add_product(data)
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc))
            return

        if self.callback:
            self.callback()
        self.destroy()


class OrdersFrame(tk.Frame):
    """Список заказов (просмотр / CRUD для администратора)."""

    COLUMNS = (
        "id", "order_date", "delivery_date", "pickup_address",
        "client_name", "pickup_code", "status", "articles_text"
    )
    HEADERS = (
        "№", "Дата заказа", "Дата доставки", "Пункт выдачи",
        "Клиент", "Код", "Статус", "Артикулы"
    )

    def __init__(self, parent, role, main_window):
        super().__init__(parent, bg=COLOR_MAIN)
        self.pack(fill="both", expand=True)
        self.role = role

        tk.Label(self, text="Заказы", font=FONT_TITLE, bg=COLOR_MAIN).pack(pady=5)

        if role == "Администратор":
            btns = tk.Frame(self, bg=COLOR_MAIN)
            btns.pack(fill="x", padx=10)
            tk.Button(btns, text="Добавить", font=FONT, bg=COLOR_ACCENT, fg="white",
                      command=self.add_order).pack(side="left", padx=3)
            tk.Button(btns, text="Изменить", font=FONT, bg=COLOR_ACCENT, fg="white",
                      command=self.edit_order).pack(side="left", padx=3)
            tk.Button(btns, text="Удалить", font=FONT, bg=COLOR_ACCENT, fg="white",
                      command=self.delete_order).pack(side="left", padx=3)

        tree_frame = tk.Frame(self, bg=COLOR_MAIN)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(
            tree_frame, columns=self.COLUMNS, show="headings", height=20
        )
        for col, hdr in zip(self.COLUMNS, self.HEADERS):
            self.tree.heading(col, text=hdr)
            self.tree.column(col, width=120 if col != "articles_text" else 200)

        scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.load_orders()

    def load_orders(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for o in db.get_orders():
            self.tree.insert("", "end", iid=str(o["id"]), values=(
                o["id"], o["order_date"], o["delivery_date"],
                o.get("pickup_address", ""), o["client_name"],
                o["pickup_code"], o["status"], o["articles_text"]
            ))

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите заказ в таблице")
            return None
        return int(sel[0])

    def add_order(self):
        OrderDialog(self, "Добавить заказ", callback=self.load_orders)

    def edit_order(self):
        oid = self._selected_id()
        if oid is None:
            return
        orders = {o["id"]: o for o in db.get_orders()}
        OrderDialog(self, "Изменить заказ", order=orders[oid], callback=self.load_orders)

    def delete_order(self):
        oid = self._selected_id()
        if oid is None:
            return
        if messagebox.askyesno("Удаление", "Удалить заказ?"):
            db.delete_order(oid)
            self.load_orders()


class OrderDialog(tk.Toplevel):
    """Диалог добавления / редактирования заказа."""

    def __init__(self, parent, title, order=None, callback=None):
        super().__init__(parent)
        self.order = order
        self.callback = callback
        self.title(title)
        self.configure(bg=COLOR_MAIN)
        self.geometry("480x400")
        self.resizable(False, False)

        tk.Label(self, text=title, font=FONT_TITLE, bg=COLOR_MAIN).pack(pady=8)

        form = tk.Frame(self, bg=COLOR_SECOND, padx=15, pady=10)
        form.pack(fill="both", expand=True, padx=15)

        self.points = db.get_pickup_points()
        point_labels = [f'{p["id"]}: {p["address"]}' for p in self.points]

        fields = [
            ("order_date", "Дата заказа (дд.мм.гггг)"),
            ("delivery_date", "Дата доставки"),
            ("client_name", "ФИО клиента"),
            ("pickup_code", "Код получения"),
            ("status", "Статус"),
            ("articles_text", "Артикулы (как в Excel)"),
        ]
        self.entries = {}
        for i, (key, label) in enumerate(fields):
            tk.Label(form, text=label + ":", font=FONT, bg=COLOR_SECOND).grid(
                row=i, column=0, sticky="w", pady=3
            )
            entry = tk.Entry(form, font=FONT, width=35)
            entry.grid(row=i, column=1, pady=3)
            if order and order.get(key) is not None:
                entry.insert(0, str(order[key]))
            self.entries[key] = entry

        tk.Label(form, text="Пункт выдачи:", font=FONT, bg=COLOR_SECOND).grid(
            row=len(fields), column=0, sticky="w", pady=3
        )
        self.point_var = tk.StringVar()
        point_cb = ttk.Combobox(form, textvariable=self.point_var, font=FONT, width=33, state="readonly")
        point_cb["values"] = point_labels
        point_cb.grid(row=len(fields), column=1, pady=3)
        if order and order.get("pickup_point_id"):
            for lbl in point_labels:
                if lbl.startswith(str(order["pickup_point_id"]) + ":"):
                    self.point_var.set(lbl)
                    break
        elif point_labels:
            point_cb.current(0)

        tk.Button(
            self, text="Сохранить", font=FONT, bg=COLOR_ACCENT, fg="white",
            command=self.save
        ).pack(pady=10)

    def save(self):
        data = {k: e.get().strip() for k, e in self.entries.items()}
        try:
            data["pickup_code"] = int(data["pickup_code"])
        except ValueError:
            messagebox.showerror("Ошибка", "Код получения должен быть числом")
            return

        point_str = self.point_var.get()
        if not point_str:
            messagebox.showerror("Ошибка", "Выберите пункт выдачи")
            return
        data["pickup_point_id"] = int(point_str.split(":")[0])

        try:
            if self.order:
                db.update_order(self.order["id"], data)
            else:
                db.add_order(data)
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc))
            return

        if self.callback:
            self.callback()
        self.destroy()


def main():
    """Точка входа."""
    db.init_db()
    app = LoginWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
