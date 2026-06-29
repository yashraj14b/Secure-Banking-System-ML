import sqlite3

DB_NAME = "database.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def create_tables():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT,
        balance REAL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        username TEXT,
        type TEXT,
        amount REAL,
        time TEXT
    )
    """)

    conn.commit()
    conn.close()


def create_user(username, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, 0))
    conn.commit()
    conn.close()

def login_user(username, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    data = c.fetchone()
    conn.close()
    return data

def get_balance(username):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE username=?", (username,))
    data = c.fetchone()
    conn.close()
    return data[0] if data else 0

def update_balance(username, amount):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET balance=? WHERE username=?", (amount, username))
    conn.commit()
    conn.close()


def add_transaction(username, t_type, amount):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO transactions VALUES (?, ?, ?, datetime('now'))",
              (username, t_type, amount))
    conn.commit()
    conn.close()

def get_transactions(username):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM transactions WHERE username=?", (username,))
    data = c.fetchall()
    conn.close()
    return data