"""
routes/suppliers.py - Full CRUD for Suppliers using parameterized raw SQL.
"""

from typing import Any

from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import fetch_all, fetch_one, execute_write

suppliers_bp = Blueprint("suppliers", __name__)


@suppliers_bp.route("/")
def list_suppliers():
    search = request.args.get("q", "").strip()
    city = request.args.get("city", "").strip()

    query = """
        SELECT s.*,
               (SELECT COUNT(*) FROM materials m WHERE m.supplier_id = s.supplier_id) AS material_count,
               COALESCE((
                   SELECT SUM(pm.quantity_used * pm.unit_cost_at_use)
                   FROM project_materials pm
                   INNER JOIN materials m ON pm.material_id = m.material_id
                   WHERE m.supplier_id = s.supplier_id
               ), 0) AS total_paid
        FROM suppliers s
        WHERE 1=1
    """
    params: list[Any] = []

    if search:
        query += " AND (s.supplier_name ILIKE %s OR s.contact_person ILIKE %s OR s.email ILIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if city:
        query += " AND s.city = %s"
        params.append(city)

    query += " ORDER BY s.supplier_id DESC"

    suppliers = fetch_all(query, params)
    cities = fetch_all("SELECT DISTINCT city FROM suppliers ORDER BY city")
    return render_template(
        "suppliers/list.html",
        suppliers=suppliers,
        cities=cities,
        search=search,
        selected_city=city,
    )


@suppliers_bp.route("/add", methods=["GET", "POST"])
def add_supplier():
    if request.method == "POST":
        supplier_name = request.form.get("supplier_name", "").strip()
        contact_person = request.form.get("contact_person", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        city = request.form.get("city", "").strip()
        gst_number = request.form.get("gst_number", "").strip() or None
        rating = request.form.get("rating", "4.0").strip()

        if not all([supplier_name, contact_person, phone, email, city]):
            flash("Please fill in all required fields.", "danger")
            return render_template("suppliers/form.html", supplier=request.form, mode="add")

        sql = """
            INSERT INTO suppliers (supplier_name, contact_person, phone, email, city, gst_number, rating)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        ok, msg = execute_write(
            sql, (supplier_name, contact_person, phone, email, city, gst_number, rating)
        )
        if ok:
            flash("Supplier added successfully.", "success")
            return redirect(url_for("suppliers.list_suppliers"))
        flash(msg or "Unable to add supplier.", "danger")
        return render_template("suppliers/form.html", supplier=request.form, mode="add")

    return render_template("suppliers/form.html", supplier={}, mode="add")


@suppliers_bp.route("/edit/<int:supplier_id>", methods=["GET", "POST"])
def edit_supplier(supplier_id: int):
    supplier = fetch_one("SELECT * FROM suppliers WHERE supplier_id = %s", (supplier_id,))
    if not supplier:
        flash("Supplier not found.", "warning")
        return redirect(url_for("suppliers.list_suppliers"))

    if request.method == "POST":
        supplier_name = request.form.get("supplier_name", "").strip()
        contact_person = request.form.get("contact_person", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        city = request.form.get("city", "").strip()
        gst_number = request.form.get("gst_number", "").strip() or None
        rating = request.form.get("rating", "4.0").strip()

        if not all([supplier_name, contact_person, phone, email, city]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "suppliers/form.html", supplier=request.form, mode="edit", supplier_id=supplier_id
            )

        sql = """
            UPDATE suppliers
            SET supplier_name = %s, contact_person = %s, phone = %s, email = %s,
                city = %s, gst_number = %s, rating = %s
            WHERE supplier_id = %s
        """
        ok, msg = execute_write(
            sql, (supplier_name, contact_person, phone, email, city, gst_number, rating, supplier_id)
        )
        if ok:
            flash("Supplier updated successfully.", "success")
            return redirect(url_for("suppliers.list_suppliers"))
        flash(msg or "Unable to update supplier.", "danger")
        return render_template(
            "suppliers/form.html", supplier=request.form, mode="edit", supplier_id=supplier_id
        )

    return render_template(
        "suppliers/form.html", supplier=supplier, mode="edit", supplier_id=supplier_id
    )


@suppliers_bp.route("/delete/<int:supplier_id>", methods=["POST"])
def delete_supplier(supplier_id: int):
    ok, msg = execute_write("DELETE FROM suppliers WHERE supplier_id = %s", (supplier_id,))
    if ok:
        flash("Supplier deleted successfully.", "success")
    else:
        flash(msg or "Unable to delete supplier.", "danger")
    return redirect(url_for("suppliers.list_suppliers"))
