"""
routes/materials.py - Full CRUD for Construction Materials & Inventory Alerts.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import fetch_all, fetch_one, execute_write

materials_bp = Blueprint("materials", __name__)


@materials_bp.route("/")
def list_materials():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    low_stock_only = request.args.get("low_stock", "").strip() == "1"

    query = """
        SELECT m.*, s.supplier_name
        FROM materials m
        INNER JOIN suppliers s ON m.supplier_id = s.supplier_id
        WHERE 1=1
    """
    params: list[object] = []

    if search:
        query += " AND (m.material_name ILIKE %s OR m.category ILIKE %s OR s.supplier_name ILIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if category:
        query += " AND m.category = %s"
        params.append(category)

    if low_stock_only:
        query += " AND m.stock_qty <= m.reorder_level"

    query += " ORDER BY m.material_id DESC"

    materials = fetch_all(query, params)
    categories = fetch_all("SELECT DISTINCT category FROM materials ORDER BY category")
    return render_template(
        "materials/list.html",
        materials=materials,
        categories=categories,
        search=search,
        selected_category=category,
        low_stock_only=low_stock_only,
    )


@materials_bp.route("/add", methods=["GET", "POST"])
def add_material():
    suppliers = fetch_all("SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name")

    if request.method == "POST":
        material_name = request.form.get("material_name", "").strip()
        category = request.form.get("category", "").strip()
        unit = request.form.get("unit", "").strip()
        unit_price = request.form.get("unit_price", "").strip()
        stock_qty = request.form.get("stock_qty", "0").strip()
        reorder_level = request.form.get("reorder_level", "50").strip()
        supplier_id = request.form.get("supplier_id", "").strip()

        if not all([material_name, category, unit, unit_price, supplier_id]):
            flash("Please fill in all required fields.", "danger")
            return render_template("materials/form.html", material=request.form, suppliers=suppliers, mode="add")

        sql = """
            INSERT INTO materials (material_name, category, unit, unit_price, stock_qty, reorder_level, supplier_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        ok, msg = execute_write(
            sql, (material_name, category, unit, unit_price, stock_qty, reorder_level, supplier_id)
        )
        if ok:
            flash("Material added successfully.", "success")
            return redirect(url_for("materials.list_materials"))
        flash(msg or "Unable to save material.", "danger")
        return render_template("materials/form.html", material=request.form, suppliers=suppliers, mode="add")

    return render_template("materials/form.html", material={}, suppliers=suppliers, mode="add")


@materials_bp.route("/edit/<int:material_id>", methods=["GET", "POST"])
def edit_material(material_id: int):
    material = fetch_one("SELECT * FROM materials WHERE material_id = %s", (material_id,))
    if not material:
        flash("Material not found.", "warning")
        return redirect(url_for("materials.list_materials"))

    suppliers = fetch_all("SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name")

    if request.method == "POST":
        material_name = request.form.get("material_name", "").strip()
        category = request.form.get("category", "").strip()
        unit = request.form.get("unit", "").strip()
        unit_price = request.form.get("unit_price", "").strip()
        stock_qty = request.form.get("stock_qty", "0").strip()
        reorder_level = request.form.get("reorder_level", "50").strip()
        supplier_id = request.form.get("supplier_id", "").strip()

        if not all([material_name, category, unit, unit_price, supplier_id]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "materials/form.html", material=request.form, suppliers=suppliers, mode="edit", material_id=material_id
            )

        sql = """
            UPDATE materials
            SET material_name = %s, category = %s, unit = %s, unit_price = %s,
                stock_qty = %s, reorder_level = %s, supplier_id = %s
            WHERE material_id = %s
        """
        ok, msg = execute_write(
            sql, (material_name, category, unit, unit_price, stock_qty, reorder_level, supplier_id, material_id)
        )
        if ok:
            flash("Material updated successfully.", "success")
            return redirect(url_for("materials.list_materials"))
        flash(msg or "Unable to update material.", "danger")
        return render_template(
            "materials/form.html", material=request.form, suppliers=suppliers, mode="edit", material_id=material_id
        )

    return render_template(
        "materials/form.html", material=material, suppliers=suppliers, mode="edit", material_id=material_id
    )


@materials_bp.route("/delete/<int:material_id>", methods=["POST"])
def delete_material(material_id: int):
    ok, msg = execute_write("DELETE FROM materials WHERE material_id = %s", (material_id,))
    if ok:
        flash("Material deleted successfully.", "success")
    else:
        flash(msg or "Unable to delete material.", "danger")
    return redirect(url_for("materials.list_materials"))
