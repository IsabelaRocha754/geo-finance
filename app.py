from flask import Flask, render_template, request

from categorize import categorize 
from db import add_expense, get_expenses, init_db
from parse import parse

app = Flask(__name__)
init_db()



@app.get("/")
def home():
    return render_template("index.html")



@app.get("/api/expenses")
def list_expenses():
    return get_expenses()



@app.post("/api/expenses")
def create_expense():
    data = request.get_json()
    text = data.get("text", "")

    try:
        title, cents = parse(text)
    except ValueError:
        return {"error": "Use this format: uber 14.99"}, 400

    category = categorize(title)
    add_expense(title, cents, category)

    return {"title": title, "amount_cents": cents, "category": category}, 201

if __name__ == "__main__":
    app.run(debug=True)