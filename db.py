import sqlite3

from pathlib import Path

BASE = Path(__file__).parent

# (keyword, category_id) pairs that every new account starts with
DEFAULT_KEYWORDS = [("uber", 1), ("uber eats", 2), ("ifood", 2), ("mercado", 3)]


def get_connection():
    conn = sqlite3.connect(BASE / "finance.db")
    conn.row_factory = sqlite3.Row            # lets you use row["title"]
    conn.execute("PRAGMA foreign_keys = ON")  # rejects ids that don't exist
    return conn


def init_db():
    conn = get_connection()
    conn.executescript((BASE / "schema.sql").read_text())
    conn.close()


# ---------- users ----------

def create_user(username, password_hash):
    conn = get_connection()
    user_id = conn.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    ).lastrowid
    for keyword, category_id in DEFAULT_KEYWORDS:
        conn.execute(
            "INSERT INTO keywords (user_id, keyword, category_id) VALUES (?, ?, ?)",
            (user_id, keyword, category_id)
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


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row

def set_password(user_id, password_hash):
    conn = get_connection()
    conn.execute("UPDATE users SET password_hash = ? WHERE id = ?"), (password_hash, user_id)
    conn.commit()
    conn.close()

# ---------- categories and keywords ----------

def get_categories():
    conn = get_connection()
    rows = conn.execute("SELECT id, name FROM categories").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_keywords(user_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT keywords.keyword, categories.name AS category
        FROM keywords
        JOIN categories ON keywords.category_id = categories.id
        WHERE keywords.user_id = ?
    """, (user_id,)).fetchall()
    conn.close()
    return {row["keyword"]: row["category"] for row in rows}


# ---------- expenses ----------

def add_expense(user_id, title, amount_cents, category):
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM categories WHERE name = ?", (category,)
    ).fetchone()
    cursor = conn.execute("""
        INSERT INTO expenses (user_id, title, amount_cents, category_id)
        VALUES (?, ?, ?, ?)
    """, (user_id, title, amount_cents, row["id"]))
    conn.commit()
    conn.close()
    return cursor.lastrowid


def get_expenses(user_id, category=None, date_from=None, date_to=None):
    query = """
        SELECT expenses.id, expenses.title, expenses.amount_cents,
               date(expenses.created_at, '-3 hours') AS date,
               categories.name AS category
        FROM expenses
        JOIN categories ON expenses.category_id = categories.id
        WHERE expenses.user_id = ?
    """
    params = [user_id]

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


def set_category(user_id, expense_id, category_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT title FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id)
    ).fetchone()
    if row is None:  # doesn't exist, or belongs to the other person
        conn.close()
        return False
    conn.execute(
        "UPDATE expenses SET category_id = ? WHERE id = ? AND user_id = ?",
        (category_id, expense_id, user_id)
    )
    conn.execute("""
        INSERT INTO keywords (user_id, keyword, category_id) VALUES (?, ?, ?)
        ON CONFLICT(user_id, keyword) DO UPDATE SET category_id = excluded.category_id
    """, (user_id, row["title"], category_id))
    conn.commit()
    conn.close()
    return True


def delete_expense(user_id, expense_id):
    conn = get_connection()
    conn.execute(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id)
    )
    conn.commit()
    conn.close()


# ---------- dashboard ----------

def get_summary(user_id, month):
    conn = get_connection()
    by_category = conn.execute("""
        SELECT categories.name AS category, SUM(expenses.amount_cents) AS total_cents
        FROM expenses
        JOIN categories ON expenses.category_id = categories.id
        WHERE strftime('%Y-%m', expenses.created_at, '-3 hours') = ?
          AND expenses.user_id = ?
        GROUP BY categories.name
        ORDER BY total_cents DESC
    """, (month, user_id)).fetchall()

    by_month = conn.execute("""
        SELECT strftime('%Y-%m', created_at, '-3 hours') AS month,
               SUM(amount_cents) AS total_cents
        FROM expenses
        WHERE user_id = ?
        GROUP BY month
        ORDER BY month
    """, (user_id,)).fetchall()
    conn.close()
    return {
        "by_category": [dict(row) for row in by_category],
        "by_month": [dict(row) for row in by_month],
    }

def set_income(user_id, month, amount_cents):
    conn = get_connection()
    conn.execute("""
        INSERT INTO incomes (user_id, month, amount_cents) VALUES (?, ?, ?)
        ON CONFLICT(user_id, month) DO UPDATE SET amount_cents = excluded.amount_cents
    """, (user_id, month, amount_cents))
    conn.commit()
    conn.close()


def get_income(user_id, month):
    # the most recent income set in this month or before it
    conn = get_connection()
    row = conn.execute("""
        SELECT amount_cents FROM incomes
        WHERE user_id = ? AND month <= ?
        ORDER BY month DESC
        LIMIT 1
    """, (user_id, month)).fetchone()
    conn.close()
    return row["amount_cents"] if row else 0