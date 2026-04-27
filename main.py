import psycopg2

try:
    conn = psycopg2.connect(
        dbname="shop_new",
        user="postgres",
        password="postgres12345",
        host="127.0.0.1",
        port="5435"
    )
    print("Підключення успішне")
except psycopg2.OperationalError as e:
    print("Помилка підключення до БД:", e)
    exit()

cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS sales CASCADE;")
cur.execute("DROP TABLE IF EXISTS clients CASCADE;")
cur.execute("DROP TABLE IF EXISTS products CASCADE;")
conn.commit()

cur.execute("""
CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT CHECK (type IN ('Юридична', 'Фізична')),
    address TEXT,
    phone TEXT,
    contact TEXT,
    account TEXT
);
""")

cur.execute("""
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    price NUMERIC NOT NULL,
    quantity INTEGER NOT NULL
);
""")

cur.execute("""
CREATE TABLE sales (
    id SERIAL PRIMARY KEY,
    date DATE,
    client_id INTEGER REFERENCES clients(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    discount INTEGER CHECK (discount BETWEEN 3 AND 20),
    payment TEXT CHECK (payment IN ('готівка', 'безготівковий')),
    delivery BOOLEAN,
    delivery_cost NUMERIC
);
""")

conn.commit()

cur.execute("""
INSERT INTO clients (name, type, address, phone, contact, account) VALUES
('TechnoMarket LLC', 'Юридична', 'Київ, вул. Хрещатик 10', '+380501112233', 'Іван Петренко', 'UA123456789'),
('SmartShop', 'Юридична', 'Львів, вул. Шевченка 5', '+380671234567', 'Олена Коваль', 'UA987654321'),
('Іваненко Іван', 'Фізична', 'Одеса, вул. Дерибасівська 3', '+380931112233', 'Іваненко І.', 'UA111222333'),
('ТОВ DigitalWorld', 'Юридична', 'Харків, вул. Сумська 25', '+380991234567', 'Андрій Бондар', 'UA444555666');
""")

cur.execute("""
INSERT INTO products (name, price, quantity) VALUES
('Ноутбук ASUS', 35000, 15),
('Смартфон Samsung Galaxy', 25000, 20),
('Телевізор LG 55"', 30000, 10),
('Навушники Sony', 5000, 50),
('Клавіатура Logitech', 1500, 40),
('Миша Logitech', 800, 60),
('Монітор Dell 24"', 8000, 25),
('Планшет iPad', 28000, 12),
('Смарт-годинник Apple Watch', 18000, 18),
('Колонки JBL', 4000, 30);
""")

cur.execute("""
INSERT INTO sales (date, client_id, product_id, quantity, discount, payment, delivery, delivery_cost) VALUES
('2024-01-10', 1, 1, 2, 5, 'готівка', TRUE, 200),
('2024-01-12', 2, 2, 1, 10, 'безготівковий', FALSE, 0),
('2024-01-15', 3, 4, 3, 7, 'готівка', TRUE, 150),
('2024-01-18', 4, 3, 1, 15, 'безготівковий', TRUE, 300),
('2024-01-20', 1, 5, 5, 3, 'готівка', FALSE, 0),
('2024-01-22', 2, 6, 4, 5, 'безготівковий', FALSE, 0),
('2024-01-25', 3, 7, 2, 8, 'готівка', TRUE, 100),
('2024-01-28', 4, 8, 1, 12, 'безготівковий', TRUE, 250),
('2024-02-01', 1, 9, 2, 6, 'готівка', FALSE, 0),
('2024-02-03', 2, 10, 3, 10, 'безготівковий', TRUE, 120),
('2024-02-05', 3, 2, 2, 5, 'готівка', FALSE, 0),
('2024-02-07', 4, 1, 1, 7, 'безготівковий', TRUE, 200),
('2024-02-10', 2, 3, 2, 10, 'готівка', TRUE, 150),
('2024-02-12', 1, 4, 3, 6, 'безготівковий', FALSE, 0),
('2024-02-15', 3, 5, 4, 8, 'готівка', TRUE, 100),
('2024-02-18', 4, 6, 2, 12, 'безготівковий', TRUE, 250),
('2024-02-20', 1, 7, 1, 5, 'готівка', FALSE, 0),
('2024-02-22', 2, 8, 2, 9, 'безготівковий', TRUE, 180),
('2024-02-25', 3, 9, 3, 4, 'готівка', TRUE, 120);
""")

conn.commit()

def print_table(title, cursor):
    print(f"\n{title}")
    colnames = [desc[0] for desc in cursor.description]
    print(" | ".join(colnames))
    print("-" * 80)
    for row in cursor.fetchall():
        print(" | ".join(str(x) for x in row))


cur.execute("SELECT * FROM clients")
print_table("Clients", cur)

cur.execute("SELECT * FROM products")
print_table("Products", cur)

cur.execute("SELECT * FROM sales")
print_table("Sales", cur)


cur.execute("""
SELECT c.name, s.*
FROM sales s
JOIN clients c ON s.client_id = c.id
WHERE s.payment = 'готівка'
ORDER BY c.name ASC;
""")
print_table("Продажі за готівку", cur)


cur.execute("""
SELECT *
FROM sales
WHERE delivery = TRUE;
""")
print_table("З доставкою", cur)


cur.execute("""
SELECT 
    c.name,
    SUM(s.quantity * p.price) AS total,
    SUM(s.quantity * p.price * (1 - s.discount/100.0)) AS total_discount
FROM sales s
JOIN clients c ON s.client_id = c.id
JOIN products p ON s.product_id = p.id
GROUP BY c.name;
""")
print_table("Сума до оплати", cur)


cur.execute("""
SELECT *
FROM sales
WHERE client_id = 1;
""")
print_table("Покупки клієнта (ID=1)", cur)


cur.execute("""
SELECT 
    c.name,
    COUNT(s.id) AS total_purchases
FROM sales s
JOIN clients c ON s.client_id = c.id
GROUP BY c.name;
""")
print_table("Кількість покупок", cur)


cur.execute("""
SELECT 
    c.name,
    SUM(CASE 
        WHEN s.payment = 'готівка' 
        THEN s.quantity * p.price 
        ELSE 0 
    END) AS cash_total,
    SUM(CASE 
        WHEN s.payment = 'безготівковий' 
        THEN s.quantity * p.price 
        ELSE 0 
    END) AS non_cash_total
FROM sales s
JOIN clients c ON s.client_id = c.id
JOIN products p ON s.product_id = p.id
GROUP BY c.name;
""")
print_table("Оплата (готівка / безготівка)", cur)


cur.close()
conn.close()