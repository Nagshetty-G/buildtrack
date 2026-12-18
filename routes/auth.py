"""
routes/auth.py - Authentication (Login, Register, Logout) for BuildTrack.
Stores user credentials securely in PostgreSQL using Werkzeug password hashing.
"""

import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import fetch_one, execute_write, warmup_pool_async

auth_bp = Blueprint("auth", __name__)

_auth_initialized = False

USER_ROLES = ["Project Manager", "Site Engineer", "Procurement Lead", "Admin"]


def ensure_auth_table() -> None:
    """Create the users table if missing and seed a default demo admin account."""
    global _auth_initialized
    if _auth_initialized:
        return

    create_sql = """
        CREATE TABLE IF NOT EXISTS users (
            user_id       SERIAL PRIMARY KEY,
            full_name     VARCHAR(100) NOT NULL,
            username      VARCHAR(60)  NOT NULL UNIQUE,
            email         VARCHAR(120) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role          VARCHAR(40)  NOT NULL DEFAULT 'Project Manager',
            created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """
    ok, _ = execute_write(create_sql)
    if ok:
        row = fetch_one("SELECT COUNT(*) AS cnt FROM users")
        if row and int(row["cnt"]) == 0:
            execute_write(
                """
                INSERT INTO users (full_name, username, email, password_hash, role)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (
                    "BuildTrack Admin",
                    "admin",
                    "admin@buildtrack.in",
                    generate_password_hash("admin123"),
                    "Project Manager",
                ),
            )
        _auth_initialized = True


def _safe_next_url(next_url: str | None) -> str:
    if next_url and next_url.startswith("/") and not next_url.startswith("//"):
        return next_url
    return url_for("dashboard.index")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))

    next_url = request.args.get("next") or request.form.get("next")

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "1"

        if not identifier or not password:
            flash("Please enter your username/email and password.", "danger")
            return render_template("auth/login.html", mode="login", next_url=next_url, identifier=identifier)

        try:
            user = fetch_one(
                "SELECT * FROM users WHERE LOWER(username) = %s OR LOWER(email) = %s",
                (identifier, identifier),
            )
        except psycopg2.Error as err:
            if getattr(err, "pgcode", None) == "42P01":
                ensure_auth_table()
                user = fetch_one(
                    "SELECT * FROM users WHERE LOWER(username) = %s OR LOWER(email) = %s",
                    (identifier, identifier),
                )
            else:
                raise
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid username/email or password.", "danger")
            return render_template("auth/login.html", mode="login", next_url=next_url, identifier=identifier)

        session.permanent = remember
        session["user_id"] = user["user_id"]
        session["user_name"] = user["full_name"]
        session["username"] = user["username"]
        session["user_role"] = user["role"]

        flash(f"Welcome back, {user['full_name']}!", "success")
        return redirect(_safe_next_url(next_url))

    warmup_pool_async()
    return render_template("auth/login.html", mode="login", next_url=next_url, identifier="")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        ensure_auth_table()
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        role = request.form.get("role", "Project Manager").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([full_name, username, email, password, confirm_password]):
            flash("Please fill in all required fields.", "danger")
            return render_template("auth/login.html", mode="register", form=request.form, roles=USER_ROLES)

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("auth/login.html", mode="register", form=request.form, roles=USER_ROLES)

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("auth/login.html", mode="register", form=request.form, roles=USER_ROLES)

        if role not in USER_ROLES:
            role = "Project Manager"

        ok, msg = execute_write(
            """
            INSERT INTO users (full_name, username, email, password_hash, role)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (full_name, username, email, generate_password_hash(password), role),
        )
        if ok:
            flash("Account created successfully! Please sign in.", "success")
            return redirect(url_for("auth.login"))

        flash(msg or "Unable to create account.", "danger")
        return render_template("auth/login.html", mode="register", form=request.form, roles=USER_ROLES)

    return render_template("auth/login.html", mode="register", form={}, roles=USER_ROLES)


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    session.pop("username", None)
    session.pop("user_role", None)
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
