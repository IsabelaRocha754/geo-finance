from getpass import getpass

from werkzeug.security import generate_password_hash

from db import create_user, init_db

init_db()
username = input("Username: ").strip().lower()
password = getpass("Password: ")
create_user(username, generate_password_hash(password))
print(f"Created {username}")