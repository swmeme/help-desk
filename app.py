import os
import secrets
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from db import get_db, init_app, init_db

STATUSES = ("Aberto", "Em andamento", "Resolvido")
PRIORITIES = ("Baixa", "Média", "Alta")
CATEGORIES = ("Hardware", "Software", "Rede", "Acesso", "Outro")


def create_app(database_path=None):
    """Cria o app Flask e prepara o banco antes de receber a primeira visita."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["DATABASE"] = str(
        database_path or Path(__file__).with_name("tickets.db")
    )

    init_app(app)
    with app.app_context():
        init_db()

    register_routes(app)
    return app


def register_routes(app):
    @app.route("/")
    def index():
        """Lista os chamados e permite filtrar por status e prioridade."""
        database_connection = get_db()
        status_filter = request.args.get("status", "")
        priority_filter = request.args.get("priority", "")

        filters = []
        filter_values = []
        if status_filter in STATUSES:
            filters.append("status = ?")
            filter_values.append(status_filter)
        if priority_filter in PRIORITIES:
            filters.append("priority = ?")
            filter_values.append(priority_filter)

        query = "SELECT * FROM tickets"
        if filters:
            # Os valores ficam separados da consulta para evitar injeção de SQL.
            query += " WHERE " + " AND ".join(filters)
        query += (
            " ORDER BY CASE priority WHEN 'Alta' THEN 1 "
            "WHEN 'Média' THEN 2 ELSE 3 END, created_at DESC"
        )

        tickets = database_connection.execute(query, filter_values).fetchall()

        status_rows = database_connection.execute(
            "SELECT status, COUNT(*) AS total FROM tickets GROUP BY status"
        ).fetchall()
        status_counts = {row["status"]: row["total"] for row in status_rows}
        for status_name in STATUSES:
            status_counts.setdefault(status_name, 0)

        return render_template(
            "index.html",
            tickets=tickets,
            status_counts=status_counts,
            statuses=STATUSES,
            priorities=PRIORITIES,
            selected_status=status_filter,
            selected_priority=priority_filter,
        )

    @app.route("/tickets/new", methods=("GET", "POST"))
    def new_ticket():
        """Mostra o formulário ou grava um novo chamado depois da validação."""
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            requester = request.form.get("requester", "").strip()
            assignee = request.form.get("assignee", "").strip()
            category = request.form.get("category", "Outro")
            priority = request.form.get("priority", "Média")

            if not title or not description or not requester:
                flash("Preencha título, descrição e solicitante.", "error")
            elif len(assignee) > 80:
                flash("O responsável deve ter no máximo 80 caracteres.", "error")
            elif category not in CATEGORIES or priority not in PRIORITIES:
                flash("Categoria ou prioridade inválida.", "error")
            else:
                database_connection = get_db()
                database_connection.execute(
                    "INSERT INTO tickets "
                    "(title, description, requester, assignee, category, priority) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (title, description, requester, assignee, category, priority),
                )
                # O commit confirma a gravação antes de voltar para a lista.
                database_connection.commit()
                flash("Chamado aberto.", "success")
                return redirect(url_for("index"))

        return render_template(
            "ticket_form.html", categories=CATEGORIES, priorities=PRIORITIES
        )

    @app.route("/tickets/<int:ticket_id>")
    def ticket_detail(ticket_id):
        """Mostra um chamado específico ou responde 404 se ele não existir."""
        database_connection = get_db()
        ticket = database_connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        if ticket is None:
            abort(404)
        return render_template(
            "ticket_detail.html", ticket=ticket, statuses=STATUSES
        )

    @app.route("/tickets/<int:ticket_id>/status", methods=("POST",))
    def update_status(ticket_id):
        """Atualiza o status e confirma se o chamado existia."""
        new_status = request.form.get("status", "")
        if new_status not in STATUSES:
            abort(400)

        database_connection = get_db()
        update_result = database_connection.execute(
            "UPDATE tickets SET status = ?, updated_at = datetime('now') "
            "WHERE id = ?",
            (new_status, ticket_id),
        )
        database_connection.commit()

        # rowcount igual a zero significa que nenhum chamado foi encontrado.
        if update_result.rowcount == 0:
            abort(404)

        flash("Status atualizado.", "success")
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))


if __name__ == "__main__":
    create_app().run()
