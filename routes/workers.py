"""
routes/workers.py - Full CRUD for Workers using parameterized raw SQL.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import fetch_all, fetch_one, execute_write

workers_bp = Blueprint("workers", __name__)

WORKER_STATUSES = ["Available", "Assigned", "On Leave"]


@workers_bp.route("/")
def list_workers():
    search = request.args.get("q", "").strip()
    trade = request.args.get("trade", "").strip()
    status = request.args.get("status", "").strip()

    query = """
        SELECT w.*,
               (SELECT COUNT(*) FROM project_workers pw WHERE pw.worker_id = w.worker_id) AS assigned_projects
        FROM workers w
        WHERE 1=1
    """
    params: list[str] = []

    if search:
        query += " AND (w.full_name ILIKE %s OR w.skill_trade ILIKE %s OR w.city ILIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if trade:
        query += " AND w.skill_trade = %s"
        params.append(trade)

    if status:
        query += " AND w.status = %s"
        params.append(status)

    query += " ORDER BY w.worker_id DESC"

    workers = fetch_all(query, params)
    trades = fetch_all("SELECT DISTINCT skill_trade FROM workers ORDER BY skill_trade")
    return render_template(
        "workers/list.html",
        workers=workers,
        trades=trades,
        statuses=WORKER_STATUSES,
        search=search,
        selected_trade=trade,
        selected_status=status,
    )


@workers_bp.route("/add", methods=["GET", "POST"])
def add_worker():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        skill_trade = request.form.get("skill_trade", "").strip()
        phone = request.form.get("phone", "").strip()
        daily_wage = request.form.get("daily_wage", "").strip()
        city = request.form.get("city", "").strip()
        experience_years = request.form.get("experience_years", "0").strip()
        status = request.form.get("status", "Available").strip()

        if not all([full_name, skill_trade, phone, daily_wage, city]):
            flash("Please fill in all required fields.", "danger")
            return render_template("workers/form.html", worker=request.form, statuses=WORKER_STATUSES, mode="add")

        sql = """
            INSERT INTO workers (full_name, skill_trade, phone, daily_wage, city, experience_years, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        ok, msg = execute_write(
            sql, (full_name, skill_trade, phone, daily_wage, city, experience_years, status)
        )
        if ok:
            flash("Worker added successfully.", "success")
            return redirect(url_for("workers.list_workers"))
        flash(msg or "Unable to add worker.", "danger")
        return render_template("workers/form.html", worker=request.form, statuses=WORKER_STATUSES, mode="add")

    return render_template("workers/form.html", worker={}, statuses=WORKER_STATUSES, mode="add")


@workers_bp.route("/edit/<int:worker_id>", methods=["GET", "POST"])
def edit_worker(worker_id: int):
    worker = fetch_one("SELECT * FROM workers WHERE worker_id = %s", (worker_id,))
    if not worker:
        flash("Worker not found.", "warning")
        return redirect(url_for("workers.list_workers"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        skill_trade = request.form.get("skill_trade", "").strip()
        phone = request.form.get("phone", "").strip()
        daily_wage = request.form.get("daily_wage", "").strip()
        city = request.form.get("city", "").strip()
        experience_years = request.form.get("experience_years", "0").strip()
        status = request.form.get("status", "Available").strip()

        if not all([full_name, skill_trade, phone, daily_wage, city]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "workers/form.html", worker=request.form, statuses=WORKER_STATUSES, mode="edit", worker_id=worker_id
            )

        sql = """
            UPDATE workers
            SET full_name = %s, skill_trade = %s, phone = %s, daily_wage = %s,
                city = %s, experience_years = %s, status = %s
            WHERE worker_id = %s
        """
        ok, msg = execute_write(
            sql, (full_name, skill_trade, phone, daily_wage, city, experience_years, status, worker_id)
        )
        if ok:
            flash("Worker updated successfully.", "success")
            return redirect(url_for("workers.list_workers"))
        flash(msg or "Unable to update worker.", "danger")
        return render_template(
            "workers/form.html", worker=request.form, statuses=WORKER_STATUSES, mode="edit", worker_id=worker_id
        )

    return render_template(
        "workers/form.html", worker=worker, statuses=WORKER_STATUSES, mode="edit", worker_id=worker_id
    )


@workers_bp.route("/delete/<int:worker_id>", methods=["POST"])
def delete_worker(worker_id: int):
    ok, msg = execute_write("DELETE FROM workers WHERE worker_id = %s", (worker_id,))
    if ok:
        flash("Worker deleted successfully.", "success")
    else:
        flash(msg or "Unable to delete worker.", "danger")
    return redirect(url_for("workers.list_workers"))
