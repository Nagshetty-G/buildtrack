"""
routes/clients.py - Full CRUD for Clients using parameterized raw SQL.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import fetch_all, fetch_one, execute_write

clients_bp = Blueprint("clients", __name__)


@clients_bp.route("/")
def list_clients():
    search = request.args.get("q", "").strip()
    city = request.args.get("city", "").strip()

    query = """
        SELECT c.*,
               (SELECT COUNT(*) FROM projects p WHERE p.client_id = c.client_id) AS project_count
        FROM clients c
        WHERE 1=1
    """
    params: list[object] = []

    if search:
        query += " AND (c.client_name ILIKE %s OR c.company_name ILIKE %s OR c.email ILIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if city:
        query += " AND c.city = %s"
        params.append(city)

    query += " ORDER BY c.client_id DESC"

    clients = fetch_all(query, params)
    cities = fetch_all("SELECT DISTINCT city FROM clients ORDER BY city")
    return render_template(
        "clients/list.html",
        clients=clients,
        cities=cities,
        search=search,
        selected_city=city,
    )


@clients_bp.route("/add", methods=["GET", "POST"])
def add_client():
    if request.method == "POST":
        client_name = request.form.get("client_name", "").strip()
        company_name = request.form.get("company_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        state = request.form.get("state", "").strip()
        gst_number = request.form.get("gst_number", "").strip() or None

        if not all([client_name, company_name, email, phone, city, state]):
            flash("Please fill in all required fields.", "danger")
            return render_template("clients/form.html", client=request.form, mode="add")

        sql = """
            INSERT INTO clients (client_name, company_name, email, phone, city, state, gst_number)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        ok, msg = execute_write(sql, (client_name, company_name, email, phone, city, state, gst_number))
        if ok:
            flash("Client added successfully.", "success")
            return redirect(url_for("clients.list_clients"))
        flash(msg or "Unable to add client.", "danger")
        return render_template("clients/form.html", client=request.form, mode="add")

    return render_template("clients/form.html", client={}, mode="add")


@clients_bp.route("/edit/<int:client_id>", methods=["GET", "POST"])
def edit_client(client_id: int):
    client = fetch_one("SELECT * FROM clients WHERE client_id = %s", (client_id,))
    if not client:
        flash("Client not found.", "warning")
        return redirect(url_for("clients.list_clients"))

    if request.method == "POST":
        client_name = request.form.get("client_name", "").strip()
        company_name = request.form.get("company_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        state = request.form.get("state", "").strip()
        gst_number = request.form.get("gst_number", "").strip() or None

        if not all([client_name, company_name, email, phone, city, state]):
            flash("Please fill in all required fields.", "danger")
            return render_template("clients/form.html", client=request.form, mode="edit", client_id=client_id)

        sql = """
            UPDATE clients
            SET client_name = %s, company_name = %s, email = %s, phone = %s,
                city = %s, state = %s, gst_number = %s
            WHERE client_id = %s
        """
        ok, msg = execute_write(
            sql, (client_name, company_name, email, phone, city, state, gst_number, client_id)
        )
        if ok:
            flash("Client updated successfully.", "success")
            return redirect(url_for("clients.list_clients"))
        flash(msg or "Unable to update client.", "danger")
        return render_template("clients/form.html", client=request.form, mode="edit", client_id=client_id)

    return render_template("clients/form.html", client=client, mode="edit", client_id=client_id)


@clients_bp.route("/delete/<int:client_id>", methods=["POST"])
def delete_client(client_id: int):
    ok, msg = execute_write("DELETE FROM clients WHERE client_id = %s", (client_id,))
    if ok:
        flash("Client deleted successfully.", "success")
    else:
        flash(msg or "Unable to delete client.", "danger")
    return redirect(url_for("clients.list_clients"))