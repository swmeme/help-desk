from pathlib import Path

import sqlite3
from flask import current_app, g


def get_db():
    """Abre uma conexão com o SQLite e reutiliza durante a mesma requisição."""
    if "database_connection" not in g:
        g.database_connection = sqlite3.connect(current_app.config["DATABASE"])
        g.database_connection.row_factory = sqlite3.Row
    return g.database_connection


def close_db(_error=None):
    """Fecha a conexão quando a requisição termina."""
    database_connection = g.pop("database_connection", None)
    if database_connection is not None:
        database_connection.close()


def init_db():
    """Cria a tabela e aplica uma migração simples para bancos antigos."""
    database_connection = get_db()
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    database_connection.executescript(schema)

    existing_columns = {
        row["name"]
        for row in database_connection.execute("PRAGMA table_info(tickets)").fetchall()
    }
    if "assignee" not in existing_columns:
        database_connection.execute(
            "ALTER TABLE tickets "
            "ADD COLUMN assignee TEXT NOT NULL DEFAULT ''"
        )

    database_connection.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
