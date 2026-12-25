CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, 
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS keywords (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    keyword TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    UNIQUE (user_id, keyword)
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO categories (id, name) VALUES
    (1, 'transport'),
    (2, 'food'),
    (3, 'groceries'),
    (4, 'uncategorized'),
    (5, 'leisure'),
    (6, 'health'),
    (7, 'home'),
    (8, 'clothes'),
    (9, 'accessories'),
    (10, 'gifts');

INSERT OR IGNORE INTO keywords (keyword, category_id) VALUES
    ('uber', 1),
    ('uber eats', 2),
    ('ifood', 2),
    ('mercado', 3);

CREATE TABLE IF NOT EXISTS incomes (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    month TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    UNIQUE (user_id, month)
);