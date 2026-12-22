"""SQLite persistence. Compatible with the older expenses table."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'expenses.db'


def connect():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with connect() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            date TEXT NOT NULL)''')
        conn.execute('''CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY, amount REAL NOT NULL CHECK(amount > 0))''')


def add_expense(category, amount, description, date):
    with connect() as conn:
        conn.execute('INSERT INTO expenses (category,amount,description,date) VALUES (?,?,?,?)',
                     (category, amount, description, date))


def get_expenses(month=None):
    with connect() as conn:
        if month is None:
            return conn.execute('SELECT * FROM expenses ORDER BY date DESC,id DESC').fetchall()
        return conn.execute('''SELECT * FROM expenses WHERE substr(date,1,7)=?
                               ORDER BY date DESC,id DESC''', (month,)).fetchall()


def save_budget(month, amount):
    with connect() as conn:
        conn.execute('''INSERT INTO budgets(month,amount) VALUES (?,?)
                        ON CONFLICT(month) DO UPDATE SET amount=excluded.amount''',
                     (month, amount))


def get_budget(month):
    with connect() as conn:
        row = conn.execute('SELECT amount FROM budgets WHERE month=?', (month,)).fetchone()
    return row[0] if row else None


initialize_db()
