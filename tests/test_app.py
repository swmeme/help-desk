import os
import sqlite3
import tempfile
import unittest

from app import create_app
from db import get_db


class HelpDeskTestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app(os.path.join(self.temp.name, "test.db"))
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def test_index_starts_empty(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Nenhum chamado", response.data)

    def test_create_ticket(self):
        response = self.client.post(
            "/tickets/new",
            data={
                "title": "Impressora sem papel",
                "description": "A impressora do financeiro não está imprimindo.",
                "requester": "Ana",
                "assignee": "Carlos",
                "category": "Hardware",
                "priority": "Alta",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Impressora sem papel", response.data)
        self.assertIn(b"Carlos", response.data)
        self.assertIn(b"Chamado aberto", response.data)

        with self.app.app_context():
            total = get_db().execute("SELECT COUNT(*) AS total FROM tickets").fetchone()
            self.assertEqual(total["total"], 1)

    def test_create_ticket_requires_fields(self):
        response = self.client.post(
            "/tickets/new",
            data={"title": "", "description": "", "requester": ""},
            follow_redirects=True,
        )

        self.assertIn(b"Preencha", response.data)
        with self.app.app_context():
            total = get_db().execute("SELECT COUNT(*) AS total FROM tickets").fetchone()
            self.assertEqual(total["total"], 0)

    def test_existing_database_migration_keeps_tickets(self):
        database_path = os.path.join(self.temp.name, "old.db")
        connection = sqlite3.connect(database_path)
        connection.execute(
            """
            CREATE TABLE tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                requester TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Aberto',
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        connection.execute(
            """
            INSERT INTO tickets (title, description, requester, category, priority)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("Chamado antigo", "Descrição de teste", "Ana", "Hardware", "Média"),
        )
        connection.commit()
        connection.close()

        old_database_app = create_app(database_path)
        with old_database_app.app_context():
            ticket = get_db().execute(
                "SELECT id, title, assignee FROM tickets"
            ).fetchone()

        self.assertEqual(ticket["id"], 1)
        self.assertEqual(ticket["title"], "Chamado antigo")
        self.assertEqual(ticket["assignee"], "")

    def test_update_status(self):
        self.client.post(
            "/tickets/new",
            data={
                "title": "VPN cai",
                "description": "A conexão cai a cada 10 minutos.",
                "requester": "Bruno",
                "category": "Rede",
                "priority": "Média",
            },
        )

        with self.app.app_context():
            ticket = get_db().execute("SELECT id FROM tickets").fetchone()

        response = self.client.post(
            f"/tickets/{ticket['id']}/status",
            data={"status": "Resolvido"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Status atualizado", response.data)

        with self.app.app_context():
            updated = get_db().execute(
                "SELECT status FROM tickets WHERE id = ?", (ticket["id"],)
            ).fetchone()
            self.assertEqual(updated["status"], "Resolvido")


if __name__ == "__main__":
    unittest.main()
