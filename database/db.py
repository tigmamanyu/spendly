"""SQLite setup and development seed data for Spendly."""

import sqlite3
from datetime import date
from pathlib import Path

from werkzeug.security import generate_password_hash


DB_PATH = Path(__file__).resolve().parent.parent / "expense_tracker.db"


def get_db():
    """Open the project database with row access and foreign keys enabled."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create the application tables when they do not already exist."""
    connection = get_db()
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users (id)
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


def seed_db():
    """Insert one demo user and eight expenses when the database is empty."""
    connection = get_db()
    try:
        existing_user = connection.execute("SELECT 1 FROM users LIMIT 1").fetchone()
        if existing_user:
            return

        cursor = connection.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (
                "Demo User",
                "demo@spendly.com",
                generate_password_hash("demo123"),
            ),
        )
        user_id = cursor.lastrowid
        today = date.today()
        expenses = [
            (user_id, 12.50, "Food", today.replace(day=1).isoformat(), "Coffee and breakfast"),
            (user_id, 24.00, "Transport", today.replace(day=3).isoformat(), "Bus pass"),
            (user_id, 65.99, "Bills", today.replace(day=5).isoformat(), "Internet bill"),
            (user_id, 18.75, "Health", today.replace(day=7).isoformat(), "Pharmacy"),
            (user_id, 32.00, "Entertainment", today.replace(day=9).isoformat(), "Movie ticket"),
            (user_id, 48.20, "Shopping", today.replace(day=11).isoformat(), "Household items"),
            (user_id, 9.40, "Other", today.replace(day=13).isoformat(), "Miscellaneous expense"),
            (user_id, 21.30, "Food", today.replace(day=15).isoformat(), "Lunch"),
        ]
        connection.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            expenses,
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
