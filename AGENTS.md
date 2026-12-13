# Repository Guidelines

## Project Structure & Module Organization

This repository is a small Flask expense tracker. `app.py` defines the Flask application and routes. Database connection and setup helpers belong in `database/`; Jinja templates are in `templates/`; browser assets are in `static/css/`, `static/js/`, and `static/images/`. Keep new routes near related routes, and keep database operations in the database module rather than embedding SQL in templates.

## Build, Test, and Development Commands

There is no separate frontend build step. From the repository root, install dependencies and run the local server with:

```powershell
python -m pip install -r requirements.txt
python -m flask --app app run --debug --port 5001
```

Open `http://127.0.0.1:5001`. Run automated tests with `python -m pytest`. Pytest and pytest-flask are included in `requirements.txt`; add tests under `tests/` using `test_*.py` filenames as features are implemented.

## Coding Style & Naming Conventions

Use Python 4-space indentation, `snake_case` for functions and variables, and clear route handlers that delegate persistence to `database/`. Keep HTML in Jinja templates and CSS/JavaScript in their existing `static/` directories. Use descriptive lowercase filenames. No formatter or linter is configured, so keep changes consistent with nearby code and avoid unrelated formatting edits.

## Testing Guidelines

No project test suite is currently tracked. When adding behavior, include focused pytest coverage, especially for route responses, input validation, and database changes. Prefer Flask's test client for request-level tests; isolate database state so tests do not modify a developer's local data. Run `python -m pytest` before submitting.

## Commit & Pull Request Guidelines

Recent commits use a short, lowercase area prefix and colon, such as `landing: redesign hero section`. Follow that pattern with an imperative summary (for example, `database: add expense schema`). Pull requests should explain the behavior changed, note relevant testing, link related issues when available, and include screenshots for visible template or styling changes.

## Security & Configuration

Keep secrets and local configuration in environment variables; do not commit `.env` files or the local `expense_tracker.db`. Avoid exposing debug mode beyond local development.
