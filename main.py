import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk
from db import Database

db = Database()


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("ТехноСфера - Вход")
        self.root.geometry("300x200")

        # Текущий пользователь
        self.current_user = None
        self.cart = []  # Корзина (список товаров)

        if not db.connect():
            messagebox.showerror("Ошибка", "Не удалось подключиться к БД!")
            self.root.destroy()
            return

        self.setup_login_ui()

    def setup_login_ui(self):
        # Очищаем окно
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Вход в систему", font=("Arial", 14, "bold")).pack(pady=15)

        tk.Label(self.root, text="Логин:").pack()
        self.login_entry = tk.Entry(self.root)
        self.login_entry.pack(pady=5)

        tk.Button(self.root, text="Войти", command=self.login, bg="green", fg="white").pack(pady=10)
        tk.Button(self.root, text="Войти как гость", command=self.login_guest).pack()

    def login(self):
        login_name = self.login_entry.get().strip()
        if not login_name:
            messagebox.showwarning("Внимание", "Введите логин!")
            return

        query = "SELECT id, last_name, first_name, role FROM users WHERE login = %s"
        user = db.fetch_one(query, (login_name,))

        if user:
            self.current_user = user
            messagebox.showinfo("Успех", f"Добро пожаловать, {user['first_name']}!")
            self.setup_main_ui()  # Переходим на главный экран
        else:
            messagebox.showerror("Ошибка", "Пользователь не найден")

    def login_guest(self):
        # Гость (неавторизованный)
        self.current_user = {"id": None, "role": "guest", "first_name": "Гость"}
        self.setup_main_ui()

    def setup_main_ui(self):
        self.root.title(f"ТехноСфера - Каталог ({self.current_user['role']})")
        self.root.geometry("800x600")

        # Очищаем окно
        for widget in self.root.winfo_children():
            widget.destroy()

        # Верхняя панель
        top_frame = tk.Frame(self.root, bg="#333", pady=10)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text=f"Пользователь: {self.current_user['first_name']}", fg="white", bg="#333").pack(
            side=tk.LEFT, padx=10)

        # Кнопки в зависимости от роли
        if self.current_user['role'] in ['admin', 'manager']:
            tk.Button(top_frame, text="Заказы (Менеджер)", command=self.open_orders_window).pack(side=tk.RIGHT, padx=5)

        if self.current_user['role'] != 'guest':
            tk.Button(top_frame, text="Корзина", command=self.open_cart_window).pack(side=tk.RIGHT, padx=5)

        tk.Button(top_frame, text="Выйти", command=self.logout, bg="red", fg="white").pack(side=tk.RIGHT, padx=10)

        # ТАБЛИЦА КАТАЛОГА
        columns = ("id", "category", "name", "mod", "price", "stock")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("category", text="Категория")
        self.tree.heading("name", text="Название")
        self.tree.heading("mod", text="Модификация")
        self.tree.heading("price", text="Цена")
        self.tree.heading("stock", text="В наличии")

        self.tree.column("id", width=40)
        self.tree.column("category", width=100)
        self.tree.column("name", width=200)
        self.tree.column("mod", width=100)
        self.tree.column("price", width=80)
        self.tree.column("stock", width=80)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Загружаем данные из БД
        self.load_catalog()

        # Кнопка "Добавить в корзину" (доступна, если не гость)
        if self.current_user['role'] != 'guest':
            tk.Button(self.root, text="Добавить выбранный товар в корзину", command=self.add_to_cart, bg="blue",
                      fg="white").pack(pady=10)

    def load_catalog(self):
        # Очищаем таблицу
        for i in self.tree.get_children():
            self.tree.delete(i)

        # Берем данные из нашего представления
        products = db.fetch_all("SELECT * FROM v_catalog_public ORDER BY price ASC")

        for p in products:
            self.tree.insert("", tk.END, values=(
                p['product_item_id'],
                p['category'],
                p['model_name'],
                p['modification_value'],
                f"{p['price']} руб.",
                p['quantity_available']
            ))

    def logout(self):
        self.current_user = None
        self.cart = []
        self.setup_login_ui()

    def add_to_cart(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите товар из таблицы!")
            return

        item_values = self.tree.item(selected[0])['values']
        item_id = int(item_values[0])
        name = item_values[2]
        mod = item_values[3]
        price = float(str(item_values[4]).replace(' руб.', ''))
        stock = int(item_values[5])

        # Проверяем, есть ли уже этот товар в корзине
        for item in self.cart:
            if item['id'] == item_id:
                if item['qty'] < stock:
                    item['qty'] += 1
                    messagebox.showinfo("Успех", "Количество увеличено")
                else:
                    messagebox.showwarning("Внимание", "На складе больше нет!")
                return

        # Если товара нет, добавляем новый
        self.cart.append({
            'id': item_id, 'name': name, 'mod': mod, 'price': price, 'qty': 1, 'stock': stock
        })
        messagebox.showinfo("Успех", "Товар добавлен в корзину")
        self.setup_main_ui()  # Обновляем счетчик на кнопке

    def open_cart_window(self):
        if not self.cart:
            messagebox.showinfo("Корзина", "Корзина пуста")
            return

        cart_win = tk.Toplevel(self.root)
        cart_win.title("Корзина")
        cart_win.geometry("700x400")

        columns = ("name", "mod", "qty", "price", "total")
        tree = ttk.Treeview(cart_win, columns=columns, show="headings")

        tree.heading("name", text="Товар")
        tree.heading("mod", text="Модификация")
        tree.heading("qty", text="Кол-во")
        tree.heading("price", text="Цена")
        tree.heading("total", text="Сумма")

        tree.column("name", width=200)
        tree.column("mod", width=100)
        tree.column("qty", width=60, anchor="center")
        tree.column("price", width=80, anchor="e")
        tree.column("total", width=80, anchor="e")

        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        total_sum = 0
        for i, item in enumerate(self.cart):
            line_total = item['price'] * item['qty']
            total_sum += line_total
            tree.insert("", tk.END, iid=i, values=(
                item['name'], item['mod'], item['qty'], f"{item['price']} р.", f"{line_total} р."
            ))

        tk.Label(cart_win, text=f"ИТОГО: {total_sum} руб.", font=("Arial", 12, "bold")).pack(pady=5)

        # Кнопки управления
        btn_frame = tk.Frame(cart_win)
        btn_frame.pack(pady=10)

        def remove_item():
            sel = tree.selection()
            if not sel: return
            idx = int(sel[0])
            del self.cart[idx]
            cart_win.destroy()
            self.open_cart_window()
            self.setup_main_ui()

        tk.Button(btn_frame, text="Удалить из корзины", command=remove_item, bg="red", fg="white").pack(side=tk.LEFT,
                                                                                                        padx=5)

        def checkout():
            if not self.cart: return

            # Создаем уникальный номер заказа
            order_num = f"ORD-{date.today().strftime('%y%m%d')}-{self.current_user['id']}"

            # 1. Вставляем заказ (БЕЗ RETURNING id, так как это MySQL)
            q1 = """
                INSERT INTO orders (order_number, order_date, customer_full_name, created_by_user_id) 
                VALUES (%s, CURRENT_DATE, %s, %s)
            """
            success = db.execute_query(q1, (order_num,
                                            f"{self.current_user['last_name']} {self.current_user['first_name']}",
                                            self.current_user['id']))

            if not success:
                messagebox.showerror("Ошибка", "Не удалось создать заказ в БД")
                return

            # 2. Узнаем ID только что созданного заказа по его номеру
            q_get_id = "SELECT id FROM orders WHERE order_number = %s"
            res = db.fetch_one(q_get_id, (order_num,))

            if not res:
                messagebox.showerror("Ошибка", "Не удалось получить ID заказа")
                return

            order_id = res['id']

            # 3. Добавляем товары в состав заказа
            for item in self.cart:
                q2 = """
                    INSERT INTO order_items (order_id, product_item_id, quantity, unit_price) 
                    VALUES (%s, %s, %s, %s)
                """
                db.execute_query(q2, (order_id, item['id'], item['qty'], item['price']))

            # 4. Завершаем
            messagebox.showinfo("Успех", f"Заказ {order_num} успешно оформлен!")
            self.cart = []
            cart_win.destroy()
            self.setup_main_ui()

        tk.Button(btn_frame, text="Оформить заказ", command=checkout, bg="green", fg="white").pack(side=tk.LEFT, padx=5)

    # ФУНКЦИИ ДЛЯ РАБОТЫ С ЗАКАЗАМИ (МЕНЕДЖЕР И АДМИН)
    def open_orders_window(self):
        ord_win = tk.Toplevel(self.root)
        ord_win.title("Все заказы")
        ord_win.geometry("800x500")

        columns = ("id", "number", "date", "customer", "total")
        tree = ttk.Treeview(ord_win, columns=columns, show="headings")

        tree.heading("id", text="ID")
        tree.heading("number", text="Номер заказа")
        tree.heading("date", text="Дата")
        tree.heading("customer", text="Клиент")
        tree.heading("total", text="Сумма")

        tree.column("id", width=40, anchor="center")
        tree.column("number", width=120)
        tree.column("date", width=100, anchor="center")
        tree.column("customer", width=250)
        tree.column("total", width=100, anchor="e")

        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Загружаем заказы из БД
        orders = db.fetch_all("SELECT * FROM v_order_totals ORDER BY order_date DESC")
        for o in orders:
            # Превращаем дату в нормальный вид (убираем время, если оно есть)
            date_str = str(o['order_date']).split(' ')[0]
            tree.insert("", tk.END, values=(
                o['id'], o['order_number'], date_str, o['customer_full_name'], f"{o['total_amount']} р."
            ))

        def open_detail():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите заказ из списка!", parent=ord_win)
                return
            order_id = tree.item(sel[0])['values'][0]
            self.open_order_detail(order_id)

        def delete_order():
            sel = tree.selection()
            if not sel: return
            if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот заказ?", parent=ord_win):
                order_id = tree.item(sel[0])['values'][0]
                db.execute_query("DELETE FROM orders WHERE id = %s", (order_id,))
                ord_win.destroy()
                self.open_orders_window()

        btn_frame = tk.Frame(ord_win)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Посмотреть состав", command=open_detail, bg="blue", fg="white").pack(side=tk.LEFT,
                                                                                                        padx=5)

        # Кнопка удаления (доступна менеджеру и админу)
        if self.current_user['role'] in ['admin', 'manager']:
            tk.Button(btn_frame, text="Удалить заказ", command=delete_order, bg="red", fg="white").pack(side=tk.LEFT,
                                                                                                        padx=5)

    def open_order_detail(self, order_id):
        det_win = tk.Toplevel(self.root)
        det_win.title(f"Состав заказа #{order_id}")
        det_win.geometry("700x400")

        columns = ("item_id", "name", "mod", "qty", "price", "total")
        tree = ttk.Treeview(det_win, columns=columns, show="headings")

        tree.heading("item_id", text="ID поз.")
        tree.heading("name", text="Товар")
        tree.heading("mod", text="Модификация")
        tree.heading("qty", text="Кол-во")
        tree.heading("price", text="Цена за шт.")
        tree.heading("total", text="Сумма")

        tree.column("item_id", width=50, anchor="center")
        tree.column("name", width=200)
        tree.column("mod", width=120)
        tree.column("qty", width=60, anchor="center")
        tree.column("price", width=80, anchor="e")
        tree.column("total", width=80, anchor="e")

        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        query = """
            SELECT oi.id as item_id, pm.name, m.value as mod, oi.quantity, oi.unit_price
            FROM order_items oi
            JOIN product_items pi ON oi.product_item_id = pi.id
            JOIN product_models pm ON pi.model_id = pm.id
            JOIN modifications m ON pi.modification_id = m.id
            WHERE oi.order_id = %s
        """
        items = db.fetch_all(query, (order_id,))

        for i in items:
            line_total = i['quantity'] * i['unit_price']
            tree.insert("", tk.END, values=(
                i['item_id'], i['name'], i['mod'], i['quantity'], f"{i['unit_price']} р.", f"{line_total} р."
            ))

        # --- КНОПКА УДАЛЕНИЯ ПОЗИЦИИ (Только для Админа!) ---
        if self.current_user['role'] == 'admin':
            def delete_item():
                sel = tree.selection()
                if not sel: return
                if messagebox.askyesno("Подтверждение", "Удалить эту позицию из заказа?", parent=det_win):
                    item_id = tree.item(sel[0])['values'][0]
                    db.execute_query("DELETE FROM order_items WHERE id = %s", (item_id,))
                    det_win.destroy()
                    self.open_order_detail(order_id)

            tk.Button(det_win, text="Удалить позицию (Права Админа)", command=delete_item, bg="red", fg="white").pack(
                pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()


