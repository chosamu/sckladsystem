from passlib.context import CryptContext


# Используем схему, которой не требуется внешний bcrypt-backend.
# Требование курсовой: использовать passlib CryptContext.
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# Храним захэшированный пароль для тестового пользователя `admin` (пароль: `1234`)
USERS = {"admin": pwd_context.hash("1234")}


def verify_user(username: str, password: str) -> bool:
    """
    Проверяет пользователя по username и паролю.
    Возвращает True/False (без исключений) — удобно для роутов.
    """
    hashed = USERS.get(username)
    if not hashed:
        return False
    return bool(pwd_context.verify(password, hashed))


def init_db() -> None:
    """
    Заглушка для будущей инициализации БД.
    """
    return None

import sqlite3

DB_NAME = "warehouse.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # чтобы обращаться к колонкам по имени
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Таблица товаров
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''')
    # Таблица склада (остатки)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    # Таблица заказов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    # Добавим тестовые данные, если таблицы пустые
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO products (name, price) VALUES ('Товар 1', 100), ('Товар 2', 200)")
        cursor.execute("INSERT INTO stock (product_id, quantity) VALUES (1, 10), (2, 5)")
        cursor.execute("INSERT INTO orders (product_id, quantity, status) VALUES (1, 2, 'Доставлен'), (2, 1, 'В обработке')")
        conn.commit()
    conn.close()