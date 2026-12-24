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
    cursor = conn.execute(
        "INSERT INTO expenses (title, amount_cents, category_id) VALUES (?, ?, ?)",
        (title, amount_cents, row["id"])
    )
    conn.commit()
    conn.close()
    return cursor.lastrowid

def get_expenses():
    conn = get_connection()
    rows = conn.execute("""
        SELECT expenses.id, expenses.title, expenses.amount_cents, expenses.created_at, categories.name AS category
        FROM expenses
        JOIN categories ON expenses.category_id = categories.id
    """).fetchall()

    conn.close()
    return [dict(row) for row in rows]

def get_keywords():
    conn = get_connection()
    rows = conn.execute("""
        SELECT keywords.keyword, categories.name AS category
        FROM keywords
        JOIN categories ON keywords.category_id = categories.id
    """).fetchall()
    conn.close()
    return {row["keyword"]: row["category"] for row in rows}

def get_categories():
    conn = get_connection()
    rows = conn.execute("SELECT id, name FROM categories").fetchall()
    conn.close() 
    return [dict(row) for row in rows]

def set_category(expense_id, category_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT title FROM expenses WHERE Id = ?", (expense_id,)
    ).fetchone()
    conn.execute(
        "UPDATE expenses SET category_id = ? WHERE id = ?", (category_id, expense_id)
    )
    conn.execute("""
        INSERT INTO keywords (keyword, category_id) VALUES (?, ?)
        ON CONFLICT(keyword) DO UPDATE SET category_id = excluded.category_id
    """, (row["title"], category_id))
    conn.commit()
    conn.close()