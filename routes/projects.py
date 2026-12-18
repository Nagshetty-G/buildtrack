"""
routes/projects.py - Full CRUD for Projects plus Project Detail Hub
(assigning workers and logging material usage with atomic stock deduction).
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import (
    fetch_all,
    fetch_one,
    execute_write,
    get_connection,
    release_connection,
    format_db_error,
    clear_caches,
)
from typing import Any

projects_bp = Blueprint("projects", __name__)

PROJECT_STATUSES = ["Planning", "In Progress", "On Hold", "Completed", "Cancelled"]


@projects_bp.route("/")
def list_projects():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()

    query = "SELECT * FROM vw_project_summary WHERE 1=1"
    params: list[Any] = []

    if search:
        query += " AND (project_name ILIKE %s OR client_company ILIKE %s OR location_city ILIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if status:
        query += " AND status = %s"
        params.append(status)

    query += " ORDER BY project_id DESC"

    projects = fetch_all(query, params)
    return render_template(
        "projects/list.html",
        projects=projects,
        statuses=PROJECT_STATUSES,
        search=search,
        selected_status=status,
    )


@projects_bp.route("/add", methods=["GET", "POST"])
def add_project():
    clients = fetch_all("SELECT client_id, client_name, company_name FROM clients ORDER BY company_name")

    if request.method == "POST":
        project_name = request.form.get("project_name", "").strip()
        client_id = request.form.get("client_id", "").strip()
        location_city = request.form.get("location_city", "").strip()
        start_date = request.form.get("start_date", "").strip()
        end_date = request.form.get("end_date", "").strip()
        budget = request.form.get("budget", "").strip()
        status = request.form.get("status", "Planning").strip()
        completion_pct = request.form.get("completion_pct", "0").strip()

        if not all([project_name, client_id, location_city, start_date, end_date, budget]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "projects/form.html", project=request.form, clients=clients,
                statuses=PROJECT_STATUSES, mode="add"
            )

        if end_date < start_date:
            flash("End date cannot be earlier than start date.", "danger")
            return render_template(
                "projects/form.html", project=request.form, clients=clients,
                statuses=PROJECT_STATUSES, mode="add"
            )

        sql = """
            INSERT INTO projects
            (project_name, client_id, location_city, start_date, end_date, budget, status, completion_pct)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        ok, msg = execute_write(
            sql,
            (project_name, client_id, location_city, start_date, end_date, budget, status, completion_pct),
        )
        if ok:
            flash("Project created successfully.", "success")
            return redirect(url_for("projects.list_projects"))
        flash(msg or "Unable to create project.", "danger")
        return render_template(
            "projects/form.html", project=request.form, clients=clients,
            statuses=PROJECT_STATUSES, mode="add"
        )

    return render_template(
        "projects/form.html", project={}, clients=clients,
        statuses=PROJECT_STATUSES, mode="add"
    )


@projects_bp.route("/edit/<int:project_id>", methods=["GET", "POST"])
def edit_project(project_id: int):
    project = fetch_one("SELECT * FROM projects WHERE project_id = %s", (project_id,))
    if not project:
        flash("Project not found.", "warning")
        return redirect(url_for("projects.list_projects"))

    clients = fetch_all("SELECT client_id, client_name, company_name FROM clients ORDER BY company_name")

    if request.method == "POST":
        project_name = request.form.get("project_name", "").strip()
        client_id = request.form.get("client_id", "").strip()
        location_city = request.form.get("location_city", "").strip()
        start_date = request.form.get("start_date", "").strip()
        end_date = request.form.get("end_date", "").strip()
        budget = request.form.get("budget", "").strip()
        status = request.form.get("status", "Planning").strip()
        completion_pct = request.form.get("completion_pct", "0").strip()

        if not all([project_name, client_id, location_city, start_date, end_date, budget]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "projects/form.html", project=request.form, clients=clients,
                statuses=PROJECT_STATUSES, mode="edit", project_id=project_id
            )

        if end_date < start_date:
            flash("End date cannot be earlier than start date.", "danger")
            return render_template(
                "projects/form.html", project=request.form, clients=clients,
                statuses=PROJECT_STATUSES, mode="edit", project_id=project_id
            )

        sql = """
            UPDATE projects
            SET project_name = %s, client_id = %s, location_city = %s,
                start_date = %s, end_date = %s, budget = %s, status = %s, completion_pct = %s
            WHERE project_id = %s
        """
        ok, msg = execute_write(
            sql,
            (project_name, client_id, location_city, start_date, end_date,
             budget, status, completion_pct, project_id),
        )
        if ok:
            flash("Project updated successfully.", "success")
            return redirect(url_for("projects.list_projects"))
        flash(msg or "Unable to update project.", "danger")
        return render_template(
            "projects/form.html", project=request.form, clients=clients,
            statuses=PROJECT_STATUSES, mode="edit", project_id=project_id
        )

    return render_template(
        "projects/form.html", project=project, clients=clients,
        statuses=PROJECT_STATUSES, mode="edit", project_id=project_id
    )


@projects_bp.route("/delete/<int:project_id>", methods=["POST"])
def delete_project(project_id: int):
    ok, msg = execute_write("DELETE FROM projects WHERE project_id = %s", (project_id,))
    if ok:
        flash("Project deleted successfully (child tasks, worker assignments, and material usage cascaded).", "success")
    else:
        flash(msg or "Unable to delete project.", "danger")
    return redirect(url_for("projects.list_projects"))


@projects_bp.route("/<int:project_id>")
def project_detail(project_id: int):
    project = fetch_one("SELECT * FROM vw_project_summary WHERE project_id = %s", (project_id,))
    if not project:
        flash("Project not found.", "warning")
        return redirect(url_for("projects.list_projects"))

    budget_info = fetch_one("SELECT * FROM vw_budget_vs_actual WHERE project_id = %s", (project_id,))
    assigned_workers = fetch_all(
        "SELECT * FROM vw_worker_assignments WHERE project_id = %s ORDER BY assigned_date DESC",
        (project_id,),
    )
    all_workers = fetch_all("SELECT worker_id, full_name, skill_trade, daily_wage FROM workers ORDER BY full_name")
    material_usage = fetch_all(
        """
        SELECT pm.usage_id, m.material_name, m.unit, pm.quantity_used,
               pm.unit_cost_at_use, (pm.quantity_used * pm.unit_cost_at_use) AS line_total,
               pm.usage_date, pm.notes
        FROM project_materials pm
        INNER JOIN materials m ON pm.material_id = m.material_id
        WHERE pm.project_id = %s
        ORDER BY pm.usage_date DESC
        """,
        (project_id,),
    )
    all_materials = fetch_all(
        "SELECT material_id, material_name, unit, unit_price, stock_qty FROM materials ORDER BY material_name"
    )
    tasks = fetch_all(
        """
        SELECT t.*, COALESCE(w.full_name, 'Unassigned') AS worker_name
        FROM tasks t
        LEFT JOIN workers w ON t.assigned_worker_id = w.worker_id
        WHERE t.project_id = %s
        ORDER BY t.due_date ASC
        """,
        (project_id,),
    )

    return render_template(
        "projects/detail.html",
        project=project,
        budget_info=budget_info,
        assigned_workers=assigned_workers,
        all_workers=all_workers,
        material_usage=material_usage,
        all_materials=all_materials,
        tasks=tasks,
    )


@projects_bp.route("/<int:project_id>/assign-worker", methods=["POST"])
def assign_worker(project_id: int):
    worker_id = request.form.get("worker_id", "").strip()
    role_on_site = request.form.get("role_on_site", "").strip()
    assigned_date = request.form.get("assigned_date", "").strip()
    days_worked = request.form.get("days_worked", "0").strip() or "0"

    if not all([worker_id, role_on_site, assigned_date]):
        flash("Please select a worker, role, and assignment date.", "danger")
        return redirect(url_for("projects.project_detail", project_id=project_id))

    sql = """
        INSERT INTO project_workers (project_id, worker_id, role_on_site, assigned_date, days_worked)
        VALUES (%s, %s, %s, %s, %s)
    """
    ok, msg = execute_write(sql, (project_id, worker_id, role_on_site, assigned_date, days_worked))
    if ok:
        execute_write("UPDATE workers SET status = 'Assigned' WHERE worker_id = %s", (worker_id,))
        flash("Worker assigned to project.", "success")
    else:
        flash(msg or "Unable to assign worker.", "danger")
    return redirect(url_for("projects.project_detail", project_id=project_id))


@projects_bp.route("/<int:project_id>/remove-worker/<int:assignment_id>", methods=["POST"])
def remove_worker(project_id: int, assignment_id: int):
    ok, msg = execute_write("DELETE FROM project_workers WHERE assignment_id = %s", (assignment_id,))
    if ok:
        flash("Worker removed from project.", "success")
    else:
        flash(msg or "Unable to remove worker.", "danger")
    return redirect(url_for("projects.project_detail", project_id=project_id))


@projects_bp.route("/<int:project_id>/use-material", methods=["POST"])
def log_material_usage(project_id: int):
    """Logs material usage AND deducts stock_qty atomically in one transaction."""
    material_id = request.form.get("material_id", "").strip()
    qty_str = request.form.get("quantity_used", "").strip()
    usage_date = request.form.get("usage_date", "").strip()
    notes = request.form.get("notes", "").strip() or None

    if not all([material_id, qty_str, usage_date]):
        flash("Please select a material, quantity, and usage date.", "danger")
        return redirect(url_for("projects.project_detail", project_id=project_id))

    try:
        qty = float(qty_str)
        if qty <= 0:
            raise ValueError()
    except ValueError:
        flash("Quantity used must be a positive number.", "danger")
        return redirect(url_for("projects.project_detail", project_id=project_id))

    conn = None
    broken = False
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT unit_price, stock_qty, material_name FROM materials WHERE material_id = %s FOR UPDATE",
                (material_id,),
            )
            mat = cursor.fetchone()
            if not mat:
                conn.rollback()
                flash("Selected material does not exist.", "danger")
                return redirect(url_for("projects.project_detail", project_id=project_id))

            if float(mat["stock_qty"]) < qty:
                conn.rollback()
                flash(
                    f"Insufficient stock for {mat['material_name']}. Available: {mat['stock_qty']}, Requested: {qty}.",
                    "danger",
                )
                return redirect(url_for("projects.project_detail", project_id=project_id))

            cursor.execute(
                """
                INSERT INTO project_materials (project_id, material_id, quantity_used, unit_cost_at_use, usage_date, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (project_id, material_id, qty, mat["unit_price"], usage_date, notes),
            )
            cursor.execute(
                "UPDATE materials SET stock_qty = stock_qty - %s WHERE material_id = %s",
                (qty, material_id),
            )
            conn.commit()
            clear_caches()
            flash("Material usage logged and inventory updated.", "success")
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        broken = True
        flash("Database connection was interrupted. Please try again.", "danger")
    except psycopg2.Error as err:
        if conn:
            conn.rollback()
        flash(format_db_error(err), "danger")
    finally:
        release_connection(conn, broken=broken)

    return redirect(url_for("projects.project_detail", project_id=project_id))