
import sqlite3

DATABASE_NAME = "expenses.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn



def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            transaction_type TEXT DEFAULT 'Expense'
        )
    """)

    conn.commit()

    # Add transaction_type to existing databases
    columns = conn.execute(
        "PRAGMA table_info(expenses)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "transaction_type" not in column_names:
        conn.execute("""
            ALTER TABLE expenses
            ADD COLUMN transaction_type TEXT DEFAULT 'Expense'
        """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_table()
    print("Database and expenses table created successfully!")
