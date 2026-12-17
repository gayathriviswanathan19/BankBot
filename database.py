
import sqlite3
from datetime import datetime

DB_NAME = "bankbot.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            account_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT UNIQUE NOT NULL,
            account_type TEXT NOT NULL,
            balance REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            transaction_date TEXT NOT NULL,
            FOREIGN KEY(account_id) REFERENCES accounts(account_id)
        )
    """)

    customers = [
        ("arun", "Savings", 25000),
        ("Priya", "Current", 50000),
        ("kumar", "Savings", 35000)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO accounts
        (customer_name, account_type, balance)
        VALUES (?, ?, ?)
    """, customers)

    conn.commit()
    conn.close()


def get_account_details(customer_name):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT account_id, customer_name, account_type, balance
        FROM accounts
        WHERE LOWER(customer_name) = LOWER(?)
    """, (customer_name,))

    result = cursor.fetchone()
    conn.close()
    return result


def get_transactions(account_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT transaction_type, amount, transaction_date
        FROM transactions
        WHERE account_id = ?
        ORDER BY transaction_id DESC
        LIMIT 5
    """, (account_id,))

    result = cursor.fetchall()
    conn.close()
    return result


def add_demo_transaction(customer_name, transaction_type, amount):
    account = get_account_details(customer_name)

    if not account:
        return False

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (account_id, transaction_type, amount, transaction_date)
        VALUES (?, ?, ?, ?)
    """, (
        account[0],
        transaction_type,
        amount,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()
    return True


if __name__ == "__main__":
    initialize_database()
    print("BankBot database created successfully!")


