"""
app.py - Main entry point for BuildTrack (Construction Project & Resource Management).
Registers all modular Flask Blueprints and custom INR currency formatting filters.
"""

import os
from datetime import timedelta
from typing import Any
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from routes.auth import auth_bp
from routes.chatbot import chatbot_bp
from flask import Flask, render_template, session, request, redirect, url_for, jsonify
from config import Config
from routes.dashboard import dashboard_bp
from routes.clients import clients_bp
from routes.projects import projects_bp
from routes.workers import workers_bp
from routes.materials import materials_bp
from routes.tasks import tasks_bp
import routes.suppliers


def format_inr(value: Any) -> str:
    """Format numeric amounts into Indian Rupee style (e.g., 12000000 -> ₹1,20,00,000)."""
    if value is None:
        return "₹0"
    try:
        num = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return str(value)
    if not num.is_finite():
        return str(value)

    sign = "-" if num < 0 else ""
    whole = int(abs(num).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    s = str(whole)
    if len(s) <= 3:
        return f"{sign}₹{s}"
    last3 = s[-3:]
    rest = s[:-3]
    parts: list[str] = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return f"{sign}₹{','.join(parts)},{last3}"


def create_app():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "templates"),
        static_folder=os.path.join(base_dir, "static"),
    )
    app.config.from_object(Config)
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)

    app.add_template_filter(format_inr, "inr")

    app.register_blueprint(auth_bp)
    app.register_blueprint(chatbot_bp, url_prefix="/chatbot")
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(clients_bp, url_prefix="/clients")
    app.register_blueprint(projects_bp, url_prefix="/projects")
    app.register_blueprint(workers_bp, url_prefix="/workers")
    app.register_blueprint(materials_bp, url_prefix="/materials")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(routes.suppliers.suppliers_bp, url_prefix="/suppliers")

    @app.before_request
    def require_login():
        public_endpoints = {"static", "auth.login", "auth.register", "auth.logout"}
        if request.endpoint in public_endpoints or request.endpoint is None:
            return None
        if not session.get("user_id"):
            if request.path.startswith("/chatbot/") or request.is_json:
                return jsonify({"error": "Authentication required."}), 401
            next_target = request.full_path if request.query_string else request.path
            return redirect(url_for("auth.login", next=next_target))
        return None

    @app.errorhandler(404)
    def not_found(_error: Exception):
        del _error
        return render_template(
            "base.html",
            error_title="404 - Page Not Found",
            error_msg="The requested page does not exist.",
        ), 404

    @app.errorhandler(500)
    def server_error(error: Exception):
        app.logger.exception("Unhandled server error: %s", error)
        return render_template(
            "base.html",
            error_title="500 - Server Error",
            error_msg=f"An internal error occurred: {type(error).__name__}: {error}",
        ), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)