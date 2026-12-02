import os
import secrets
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from db import get_db, init_app, init_db

STATUSES = ("Aberto", "Em andamento", "Resolvido")
PRIORITIES = ("Baixa", "Média", "Alta")
CATEGORIES = ("Hardware", "Software", "Rede", "Acesso", "Outro")


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["DATABASE"] = str(db_path or Path(__file__).with_name("tickets.db"))

    init_app(app)
    with app.app_context():
        init_db()

    register_routes(app)
    return app


def register_routes(app):
    @app.route("/")
    def index():
        db = get_db()
        status = request.args.get("status", "")
        priority = request.args.get("priority", "")

        where = []
        params = []
        if status in STATUSES:
            where.append("status = ?")
            params.append(status)
        if priority in PRIORITIES:
            where.append("priority = ?")
            params.append(priority)

        sql = "SELECT * FROM tickets"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += (
            " ORDER BY CASE priority WHEN 'Alta' THEN 1 "
            "WHEN 'Média' THEN 2 ELSE 3 END, created_at DESC"
        )

        tickets = db.execute(sql, params).fetchall()
        rows = db.execute(
            "SELECT status, COUNT(*) AS total FROM tickets GROUP BY status"
        ).fetchall()
        counts = {row["status"]: row["total"] for row in rows}
        for item in STATUSES:
            counts.setdefault(item, 0)

        return render_template(
            "index.html",
            tickets=tickets,
            counts=counts,
            statuses=STATUSES,
            priorities=PRIORITIES,
            selected_status=status,
            selected_priority=priority,
        )

    @app.route("/tickets/new", methods=("GET", "POST"))
    def new_ticket():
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
                db = get_db()
                db.execute(
                    "INSERT INTO tickets "
                    "(title, description, requester, assignee, category, priority) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (title, description, requester, assignee, category, priority),
                )
                db.commit()
                flash("Chamado aberto.", "success")
                return redirect(url_for("index"))

        return render_template(
            "ticket_form.html", categories=CATEGORIES, priorities=PRIORITIES
        )

    @app.route("/tickets/<int:ticket_id>")
    def ticket_detail(ticket_id):
        db = get_db()
        ticket = db.execute(
            "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        if ticket is None:
            abort(404)
        return render_template(
            "ticket_detail.html", ticket=ticket, statuses=STATUSES
        )

    @app.route("/tickets/<int:ticket_id>/status", methods=("POST",))
    def update_status(ticket_id):
        status = request.form.get("status", "")
        if status not in STATUSES:
            abort(400)

        db = get_db()
        result = db.execute(
            "UPDATE tickets SET status = ?, updated_at = datetime('now') "
            "WHERE id = ?",
            (status, ticket_id),
        )
        db.commit()

        if result.rowcount == 0:
            abort(404)

        flash("Status atualizado.", "success")
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))


if __name__ == "__main__":
    create_app().run()
