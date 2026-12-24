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
    get_income,
    get_keywords,
    get_summary,
    get_user,
    get_user_by_id,
    init_db,
    set_category,
    set_income,
    set_password,
)
from parse import parse, parse_cents
from translations import TRANSLATIONS

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("HTTPS_ONLY") == "1"
init_db()


# ---------- language ----------

def get_language():
    # the browser sends the phone's languages with every request
    return request.accept_languages.best_match(["pt", "en"], default="en")


def get_texts():
    return TRANSLATIONS[get_language()]


@app.context_processor
def add_texts():
    # makes {{ t.something }} and {{ lang }} available in every template
    return {"t": get_texts(), "lang": get_language()}


# ---------- login ----------

@app.before_request
def require_login():
    # runs before every route: only the login page and static files are public
    if request.endpoint in ("login", "static") or "user_id" in session:
        return None
    if request.path.startswith("/api/"):
        return {"error": get_texts()["login_again"]}, 401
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
        return render_template("login.html", error=get_texts()["wrong_login"]), 401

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

    texts = get_texts()
    user = get_user_by_id(session["user_id"])
    current = request.form.get("current", "")
    new = request.form.get("new", "")

    if not check_password_hash(user["password_hash"], current):
        message = texts["wrong_password"]
    elif len(new) < 8:
        message = texts["short_password"]
    elif new != request.form.get("confirm", ""):
        message = texts["password_mismatch"]
    else:
        set_password(user["id"], generate_password_hash(new))
        message = texts["password_changed"]

    return render_template("password.html", message=message)


# ---------- pages ----------

@app.get("/")
def home():
    user = get_user_by_id(session["user_id"])
    note = None
    if user["username"] == os.environ.get("NOTE_USER") and not get_expenses(user["id"]):
        note = os.environ.get("NOTE_TEXT")
    return render_template("index.html", name=user["username"].capitalize(), note=note)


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
        return {"error": get_texts()["format_error"]}, 400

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
        return {"error": get_texts()["not_found"]}, 404
    return {"ok": True}


@app.delete("/api/expenses/<int:expense_id>")
def remove_expense(expense_id):
    delete_expense(session["user_id"], expense_id)
    return {"ok": True}


@app.get("/api/summary")
def summary():
    month = request.args.get("month")
    data = get_summary(session["user_id"], month)
    data["income_cents"] = get_income(session["user_id"], month)
    return data


@app.put("/api/income")
def update_income():
    data = request.get_json()
    try:
        cents = parse_cents(data["amount"].strip())
    except ValueError:
        return {"error": get_texts()["income_error"]}, 400

    set_income(session["user_id"], data["month"], cents)
    return {"ok": True}


if __name__ == "__main__":
    app.run(debug=True)
