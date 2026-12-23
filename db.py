import sqlite3

def get_connection():
    conn = sqlite3.connect("finance.db")
    conn.row_factory = sqlite3.Row # lets use row["title"]
    conn.execute("PRAGMA foreign_keys = ON") # rejects a category_id that doesnt exist
    return conn

def init_db():
    conn = get_connection()
    conn.executescript(open("schema.sql").read())
    conn.close()

def add_expense(title, amount_cents, category):
    conn = get_connection()
    row = conn.execute(
        "SELECT Id FROM categories WHERE name = ?", (category,)
    ).fetchone()
    conn.execute(
        "INSERT INTO expenses (title, amount_cents, category_id) VALUES (?, ?, ?)",
        (title, amount_cents, row["id"])
    )
    conn.commit()
    conn.close()

def get_expenses():
    conn = get_connection()
    rows = conn.execute("""
        SELECT expenses.id, expenses.title, expenses.amount_cents, expenses.created_at, categories.name AS category
        FROM expenses
        JOIN categories ON expenses.category_id = categories.id
    """).fetchall()

    conn.close()
    return [dict(row) for row in rows]

if __name__ == "__main__":
    from parse import parse
    from categorize import categorize

    init_db()
    title, cents = parse("yber 14.99")
    add_expense(title, cents, categorize(title))

    for expense in get_expenses():
        print(expense)