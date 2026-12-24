import os

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from categorize import categorize
from db import (
    add_expense,
    delete_expense,
    get_categories,
    get_expenses,
    get_keywords,
    get_summary,
    get_user,
    get_user_by_id,
    init_db,
    set_category,
    set_password,
)
from parse import parse

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("HTTPS_ONLY") == "1"
init_db()


# ---------- login ----------

@app.before_request
def require_login():
    # runs before every route: only the login page and static files are public
    if request.endpoint in ("login", "static") or "user_id" in session:
        return None
    if request.path.startswith("/api/"):
        return {"error": "Please log in again"}, 401
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip().lower()
    user = get_user(username)
    if user is None or not check_password_hash(
        user["password_hash"], request.form.get("password", "")
    ):
        return render_template("login.html", error="Wrong username or password"), 401

    session.clear()
    session.permanent = True  # stay logged in for 31 days
    session["user_id"] = user["id"]
    return redirect(url_for("home"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/password", methods=["GET", "POST"])
def change_password():
    if request.method == "GET":
        return render_template("password.html")

    user = get_user_by_id(session["user_id"])
    current = request.form.get("current", "")
    new = request.form.get("new", "")

    if not check_password_hash(user["password_hash"], current):
        message = "The current password is wrong"
    elif new != request.form.get("confirm", ""):
        message = "The new passwords don't match"
    else:
        set_password(user["id"], generate_password_hash(new))
        message = "Password changed!"

    return render_template("password.html", message=message)

# ---------- pages ----------

@app.get("/")
def home():
    return render_template("index.html")


@app.get("/expenses")
def expenses_page():
    return render_template("expenses.html")


@app.get("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


# ---------- API ----------

@app.get("/api/categories")
def list_categories():
    return get_categories()


@app.get("/api/expenses")
def list_expenses():
    return get_expenses(
        session["user_id"],
        category=request.args.get("category"),
        date_from=request.args.get("from"),
        date_to=request.args.get("to"),
    )


@app.post("/api/expenses")
def create_expense():
    data = request.get_json()
    text = data.get("text", "")

    try:
        title, cents = parse(text)
    except ValueError:
        return {"error": "Use this format: uber 14.99"}, 400

    category = categorize(title, get_keywords(session["user_id"]))
    expense_id = add_expense(session["user_id"], title, cents, category)

    return {
        "id": expense_id,
        "title": title,
        "amount_cents": cents,
        "category": category,
    }, 201


@app.patch("/api/expenses/<int:expense_id>")
def update_expense(expense_id):
    data = request.get_json()
    if not set_category(session["user_id"], expense_id, data["category_id"]):
        return {"error": "Expense not found"}, 404
    return {"ok": True}


@app.delete("/api/expenses/<int:expense_id>")
def remove_expense(expense_id):
    delete_expense(session["user_id"], expense_id)
    return {"ok": True}


@app.get("/api/summary")
def summary():
    return get_summary(session["user_id"], request.args.get("month"))


if __name__ == "__main__":
    app.run(debug=True)