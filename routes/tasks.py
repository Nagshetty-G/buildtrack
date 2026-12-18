"""
routes/tasks.py - Full CRUD for Project Tasks with overdue filtering.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import fetch_all, fetch_one, execute_write

tasks_bp = Blueprint("tasks", __name__)

TASK_PRIORITIES = ["Low", "Medium", "High", "Critical"]
TASK_STATUSES = ["Pending", "In Progress", "Completed", "Delayed"]


@tasks_bp.route("/")
def list_tasks():
    search = request.args.get("q", "").strip()
    project_id = request.args.get("project_id", "").strip()
    status = request.args.get("status", "").strip()
    overdue_only = request.args.get("overdue", "").strip() == "1"

    query = """
        SELECT t.*, p.project_name, COALESCE(w.full_name, 'Unassigned') AS worker_name,
               CASE WHEN t.status <> 'Completed' AND t.due_date IS NOT NULL
                         AND t.due_date < CURRENT_DATE
                    THEN 1 ELSE 0 END AS is_overdue
        FROM tasks t
        INNER JOIN projects p ON t.project_id = p.project_id
        LEFT JOIN workers w ON t.assigned_worker_id = w.worker_id
        WHERE 1=1
    """
    params: list[str] = []

    if search:
        query += " AND (t.task_name ILIKE %s OR p.project_name ILIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term])

    if project_id:
        query += " AND t.project_id = %s"
        params.append(project_id)

    if status:
        query += " AND t.status = %s"
        params.append(status)

    if overdue_only:
        query += " AND t.status <> 'Completed' AND t.due_date < CURRENT_DATE"

    query += " ORDER BY t.due_date ASC"

    tasks = fetch_all(query, params)
    projects = fetch_all("SELECT project_id, project_name FROM projects ORDER BY project_name")
    return render_template(
        "tasks/list.html",
        tasks=tasks,
        projects=projects,
        statuses=TASK_STATUSES,
        search=search,
        selected_project=project_id,
        selected_status=status,
        overdue_only=overdue_only,
    )


@tasks_bp.route("/add", methods=["GET", "POST"])
def add_task():
    projects = fetch_all("SELECT project_id, project_name FROM projects ORDER BY project_name")
    workers = fetch_all("SELECT worker_id, full_name, skill_trade FROM workers ORDER BY full_name")

    if request.method == "POST":
        project_id = request.form.get("project_id", "").strip()
        task_name = request.form.get("task_name", "").strip()
        assigned_worker_id = request.form.get("assigned_worker_id", "").strip() or None
        priority = request.form.get("priority", "Medium").strip()
        status = request.form.get("status", "Pending").strip()
        start_date = request.form.get("start_date", "").strip()
        due_date = request.form.get("due_date", "").strip()
        progress_pct = request.form.get("progress_pct", "0").strip()

        if not all([project_id, task_name, start_date, due_date]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "tasks/form.html", task=request.form, projects=projects, workers=workers,
                priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="add"
            )

        if due_date < start_date:
            flash("Due date cannot be earlier than start date.", "danger")
            return render_template(
                "tasks/form.html", task=request.form, projects=projects, workers=workers,
                priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="add"
            )

        sql = """
            INSERT INTO tasks
            (project_id, task_name, assigned_worker_id, priority, status, start_date, due_date, progress_pct)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        ok, msg = execute_write(
            sql, (project_id, task_name, assigned_worker_id, priority, status, start_date, due_date, progress_pct)
        )
        if ok:
            flash("Task created successfully.", "success")
            return redirect(url_for("tasks.list_tasks"))
        flash(msg or "Unable to create task.", "danger")
        return render_template(
            "tasks/form.html", task=request.form, projects=projects, workers=workers,
            priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="add"
        )

    return render_template(
        "tasks/form.html", task={}, projects=projects, workers=workers,
        priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="add"
    )


@tasks_bp.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id: int):
    task = fetch_one("SELECT * FROM tasks WHERE task_id = %s", (task_id,))
    if not task:
        flash("Task not found.", "warning")
        return redirect(url_for("tasks.list_tasks"))

    projects = fetch_all("SELECT project_id, project_name FROM projects ORDER BY project_name")
    workers = fetch_all("SELECT worker_id, full_name, skill_trade FROM workers ORDER BY full_name")

    if request.method == "POST":
        project_id = request.form.get("project_id", "").strip()
        task_name = request.form.get("task_name", "").strip()
        assigned_worker_id = request.form.get("assigned_worker_id", "").strip() or None
        priority = request.form.get("priority", "Medium").strip()
        status = request.form.get("status", "Pending").strip()
        start_date = request.form.get("start_date", "").strip()
        due_date = request.form.get("due_date", "").strip()
        progress_pct = request.form.get("progress_pct", "0").strip()

        if not all([project_id, task_name, start_date, due_date]):
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "tasks/form.html", task=request.form, projects=projects, workers=workers,
                priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="edit", task_id=task_id
            )

        if due_date < start_date:
            flash("Due date cannot be earlier than start date.", "danger")
            return render_template(
                "tasks/form.html", task=request.form, projects=projects, workers=workers,
                priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="edit", task_id=task_id
            )

        sql = """
            UPDATE tasks
            SET project_id = %s, task_name = %s, assigned_worker_id = %s, priority = %s,
                status = %s, start_date = %s, due_date = %s, progress_pct = %s
            WHERE task_id = %s
        """
        ok, msg = execute_write(
            sql,
            (project_id, task_name, assigned_worker_id, priority, status, start_date, due_date, progress_pct, task_id),
        )
        if ok:
            flash("Task updated successfully.", "success")
            return redirect(url_for("tasks.list_tasks"))
        flash(msg or "Unable to update task.", "danger")
        return render_template(
            "tasks/form.html", task=request.form, projects=projects, workers=workers,
            priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="edit", task_id=task_id
        )

    return render_template(
        "tasks/form.html", task=task, projects=projects, workers=workers,
        priorities=TASK_PRIORITIES, statuses=TASK_STATUSES, mode="edit", task_id=task_id
    )


@tasks_bp.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id: int):
    ok, msg = execute_write("DELETE FROM tasks WHERE task_id = %s", (task_id,))
    if ok:
        flash("Task deleted successfully.", "success")
    else:
        flash(msg or "Unable to delete task.", "danger")
    return redirect(url_for("tasks.list_tasks"))
