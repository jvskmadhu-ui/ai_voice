"""SQLite helpers for local user accounts and conversations."""
import sqlite3
from flask import current_app, g

def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_: object = None) -> None:
    db = g.pop("db", None)
    if db is not None: db.close()

def init_db() -> None:
    db = get_db()
    db.executescript("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, role TEXT NOT NULL CHECK(role IN ('user', 'assistant')), text TEXT NOT NULL, source_url TEXT, source_title TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id)); CREATE TABLE IF NOT EXISTS searches (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, query TEXT NOT NULL, search_url TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id));""")
    columns = {row["name"] for row in db.execute("PRAGMA table_info(messages)")}
    if "source_url" not in columns: db.execute("ALTER TABLE messages ADD COLUMN source_url TEXT")
    if "source_title" not in columns: db.execute("ALTER TABLE messages ADD COLUMN source_title TEXT")
    db.commit()

def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    with app.app_context(): init_db()
