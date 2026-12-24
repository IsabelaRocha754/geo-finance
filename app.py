import os

from dotenv import load_dotenv

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from categorize import categorize 
from db import add_expense, get_expenses, init_db, get_categories, get_keywords, set_category, get_summary, delete_expense, get_user
from parse import parse

app = Flask(__name__)
load_dotenv()
app.secret_key = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
init_db()



@app.before_request
def request_login():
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
    session.permanent = True
    session["user_id"] = user["id"]
    return redirect(url_for("home"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))



@app.get("/")
def home():
    return render_template("index.html")



@app.get("/expenses")
def expenses_page():
    return render_template("expenses.html")



@app.get("/api/expenses")
def list_expenses():
    return get_expenses(
        category=request.args.get("category"),
        date_from=request.args.get("from"),
        date_to=request.args.get("to"),
    )



@app.get("/api/categories")
def list_categories():
    return get_categories()



@app.get("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


@app.get("/api/summary")
def summary():
    return get_summary(request.args.get("month"))


@app.patch("/api/expenses/<int:expense_id>")
def update_expense(expense_id):
    data = request.get_json()
    set_category(expense_id, data["category_id"])
    return {"ok": True}



@app.delete("/api/expenses/<int:expense_id>")
def remove_expense(expense_id):
    delete_expense(expense_id)
    return {"ok": True}



@app.post("/api/expenses")
def create_expense():
    data = request.get_json()
    text = data.get("text", "")

    try:
        title, cents = parse(text)
    except ValueError:
        return {"error": "Use this format: uber 14.99"}, 400

    category = categorize(title, get_keywords())
    expense_id = add_expense(title, cents, category)
    add_expense(title, cents, category)

    return {"id": expense_id, "title": title, "amount_cents": cents, "category": category}, 201

if __name__ == "__main__":
    app.run(debug=True)