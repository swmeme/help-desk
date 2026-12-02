from pathlib import Path

import sqlite3
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    db.executescript(schema)

    columns = {
        row["name"] for row in db.execute("PRAGMA table_info(tickets)").fetchall()
    }
    if "assignee" not in columns:
        db.execute(
            "ALTER TABLE tickets "
            "ADD COLUMN assignee TEXT NOT NULL DEFAULT ''"
        )

    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
