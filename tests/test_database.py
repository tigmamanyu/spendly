import importlib
import sqlite3
from datetime import date

import pytest
from werkzeug.security import check_password_hash

from database import db


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    path = tmp_path / "test_expenses.db"
    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db()
    return path


def test_connection_uses_rows_and_enforces_foreign_keys(database_path):
    connection = db.get_db()
    try:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert connection.execute("SELECT 1 AS value").fetchone()["value"] == 1
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO expenses (user_id, amount, category, date) VALUES (?, ?, ?, ?)",
                (999, 1.0, "Food", "2026-01-01"),
            )
    finally:
        connection.close()


def test_init_db_is_idempotent_and_enforces_unique_email(database_path):
    db.init_db()
    connection = db.get_db()
    try:
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = ?", ("table",)
            )
        }
        assert {"users", "expenses"} <= tables
        connection.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("First", "same@example.com", "hash"),
        )
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Second", "same@example.com", "hash"),
            )
    finally:
        connection.close()


def test_seed_db_inserts_demo_data_once(database_path):
    db.seed_db()
    db.seed_db()

    connection = db.get_db()
    try:
        users = connection.execute("SELECT * FROM users").fetchall()
        expenses = connection.execute("SELECT * FROM expenses").fetchall()
        assert len(users) == 1
        assert users[0]["name"] == "Demo User"
        assert users[0]["email"] == "demo@spendly.com"
        assert check_password_hash(users[0]["password_hash"], "demo123")
        assert len(expenses) == 8
        assert {expense["category"] for expense in expenses} == {
            "Food",
            "Transport",
            "Bills",
            "Health",
            "Entertainment",
            "Shopping",
            "Other",
        }
        assert all(
            date.fromisoformat(expense["date"]).month == date.today().month
            for expense in expenses
        )
        assert all(expense["user_id"] == users[0]["id"] for expense in expenses)
    finally:
        connection.close()


def test_app_startup_initializes_db_and_keeps_placeholder_routes(tmp_path, monkeypatch):
    # Import with an isolated path so startup cannot touch the developer database.
    path = tmp_path / "startup.db"
    monkeypatch.setattr(db, "DB_PATH", path)
    import app as app_module

    importlib.reload(app_module)
    client = app_module.app.test_client()
    assert client.get("/logout").get_data(as_text=True) == "Logout — coming in Step 3"
    connection = db.get_db()
    try:
        assert connection.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1
    finally:
        connection.close()
