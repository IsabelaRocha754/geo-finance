# Geo Finance

A personal finance web app where you log an expense by typing it like a message: `uber 14.99`.
The app works out the category, saves it and shows where your money goes.

![Home page](screenshots/home.png)

## Features

- **Type and save:** understands `14.99`, `14,99`, `1.500` and `1.500,50`
- **Automatic categories:** matches keywords and tolerates typos (`yber` → `uber`)
- **Learns from you:** when it doesn't know a category, it asks once and remembers the answer
- **Expenses table:** filter by category and date, and delete mistakes
- **Dashboard:** spending by category and by month, plus how much of your monthly income is left
- **Private accounts:** each person only sees their own expenses, income and learned words
- **Two languages:** Portuguese or English, following the phone or browser settings
- **Responsive:** works on phones and computers

## How to use it

### 1. Log an expense

On the home page, type what you bought and how much it cost, then press **Add**.
The amount always goes last.

| You type | It saves |
|---|---|
| `uber 14.99` | uber, R$ 14.99, transport |
| `uber eats 32,50` | uber eats, R$ 32.50, food |
| `yber 20` | yber, R$ 20.00, transport (typo recognized) |
| `mercado 1.500` | mercado, R$ 1,500.00, groceries |

### 2. Teach it a new category

If the app doesn't know the word, it shows the categories as buttons. Click one,
and the next time you type that word it is categorized automatically.

![Choosing a category for a new word](screenshots/category.png)

### 3. Check your expenses

The **Expenses** page lists everything you logged, newest first. Filter by category
or by date, and use **Delete** to remove a mistake.

![Expenses table with filters](screenshots/expenses.png)

### 4. See where your money goes

On the **Dashboard**, choose a month to see the total and the spending by category.
Type your monthly income to see how much is left. It carries over to the following
months until you change it.

![Dashboard with monthly income and charts](screenshots/dashboard1.png)
![Dashboard with monthly income and charts](screenshots/dashboard2.png)
![Dashboard with monthly income and charts](screenshots/dashboard3.png)
![Dashboard with monthly income and charts](screenshots/dashboard4.png)

### 5. Use it on your phone

Open the site in the phone's browser and choose **Add to Home Screen** to open it
like an app. The language follows the phone's settings.

## Built with

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, vanilla JavaScript, Chart.js
- **Hosting:** PythonAnywhere

## How it works

```
"yber 14.99"
     ↓  parse.py        splits the title from the amount
("yber", 1499)
     ↓  categorize.py   finds the category
"transport"
     ↓  db.py           saves it for the logged-in user
  SQLite
```

A category is chosen in three steps, stopping at the first match:

1. **Keyword inside the title**, longest first, so `uber eats` is food and `uber` is transport
2. **Fuzzy match** for typos, using Python's `difflib`
3. **Ask the user**, and save the answer as a new keyword

## Technical decisions

- **Rules instead of AI.** Personal expenses repeat a lot, so keywords plus fuzzy matching solve
  the problem for free, instantly and predictably.
- **Money stored as integer cents.** Floats can't represent most decimal values exactly
  (`0.1 + 0.2` is not `0.3`), so `14.99` is saved as `1499`.
- **Keywords in the database, not in the code.** The app learns new words without a new deploy.
- **Every expense query filters by user.** Changing the id in a request doesn't give access to
  another person's data.
- **Income saved per month.** A raise doesn't change the results of past months.

## Security

- Passwords are stored as salted hashes
- Every page and API route requires a login, except the login page itself
- SQL queries use parameters, which prevents SQL injection
- The secret key stays in a `.env` file, outside the repository
- There is no public sign-up: accounts are created from the command line

## Run it locally

```bash
git clone https://github.com/IsabelaRocha754/geo-finance.git
cd geo-finance
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create the secret key and your account:

```bash
python -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > .env
python create_user.py
```

Start the app and open http://127.0.0.1:5000:

```bash
python app.py
```

## Project structure

```
app.py            routes, login and language
parse.py          text → title and amount
categorize.py     title → category
db.py             all the database queries
translations.py   Portuguese and English texts
schema.sql        tables and categories
create_user.py    creates an account
templates/        HTML pages
static/           CSS and JavaScript
```

## Next steps

- Accept a date in the message, such as `uber 14.99 yesterday`
- Edit an expense from the table
- Automated tests

## Author

**Isabela Rocha**: [GitHub](https://github.com/IsabelaRocha754) · [Website](https://isabelarocha754.github.io/personal-website)