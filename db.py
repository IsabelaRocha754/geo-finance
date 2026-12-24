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

def create_user(username, password_hash):
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    )
    conn.commit()
    conn.close()

def get_user(username):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return row

def add_expense(title, amount_cents, category):
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM categories WHERE name = ?", (category,)
    ).fetchone()
    cursor = conn.execute(
        "INSERT INTO expenses (title, amount_cents, category_id) VALUES (?, ?, ?)",
        (title, amount_cents, row["id"])
    )
    conn.commit()
    conn.close()
    return cursor.lastrowid

def get_expenses(category=None, date_from=None, date_to=None):
    query = """
        SELECT expenses.id, expenses.title, expenses.amount_cents, date(expenses.created_at, '-3 hours') AS date, categories.name AS category
        FROM expenses
        JOIN categories ON expenses.category_id = categories.id
        WHERE 1 = 1
    """
    params = []

    if category:
        query += " AND categories.name = ?"
        params.append(category)
    if date_from:
        query += " AND date(expenses.created_at, '-3 hours') >= ?"
        params.append(date_from)
    if date_to:
        query += " AND date(expenses.created_at, '-3 hours') <= ?"
        params.append(date_to)

    query += " ORDER BY expenses.created_at DESC"

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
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

def delete_expense(expense_id):
    conn = get_connection()
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()

def get_summary(month):
    conn = get_connection()
    by_category = conn.execute("""
        SELECT categories.name AS category, SUM(expenses.amount_cents) AS total_cents
        FROM expenses
        JOIN categories ON expenses.category_id = categories.id
        WHERE strftime ('%Y-%m', expenses.created_at, '-3 hours') = ?
        GROUP BY categories.name
        ORDER BY total_cents DESC
    """, (month,)).fetchall()

    by_month = conn.execute("""
        SELECT strftime('%Y-%m', created_at, '-3 hours') AS month,
               SUM(amount_cents) AS total_cents
        FROM expenses
        GROUP BY month
        ORDER BY month
    """).fetchall()

    conn.close()
    return {
        "by_category": [dict(row) for row in by_category],
        "by_month": [dict(row) for row in by_month],
    }