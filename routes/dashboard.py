"""
routes/dashboard.py - Data Analysis Dashboard powered by raw SQL queries and Views.
"""

import time
from typing import Any
from flask import Blueprint, render_template
from db import fetch_one, register_cache_clear

dashboard_bp = Blueprint("dashboard", __name__)

_DASHBOARD_CACHE_TTL = 60.0
_dashboard_cache: dict[str, Any] = {"ts": 0.0, "data": None}


def clear_dashboard_cache() -> None:
    _dashboard_cache["ts"] = 0.0
    _dashboard_cache["data"] = None


register_cache_clear(clear_dashboard_cache)

SQL_QUERIES = {
    "projects_by_status": """
SELECT status, COUNT(*) AS project_count, SUM(budget) AS total_budget
FROM projects
GROUP BY status
ORDER BY project_count DESC;
""".strip(),
    "budget_vs_actual": """
SELECT project_name, budget, material_spend, labor_spend, actual_spend, budget_variance, budget_utilized_pct
FROM vw_budget_vs_actual
ORDER BY budget DESC;
""".strip(),
    "top5_costliest": """
SELECT project_name, status, budget, actual_spend, budget_utilized_pct
FROM vw_budget_vs_actual
ORDER BY actual_spend DESC
LIMIT 5;
""".strip(),
    "material_consumption": """
SELECT p.project_name,
       COUNT(pm.usage_id) AS usage_entries,
       COALESCE(SUM(pm.quantity_used * pm.unit_cost_at_use), 0) AS total_material_cost
FROM projects p
LEFT JOIN project_materials pm ON p.project_id = pm.project_id
GROUP BY p.project_id, p.project_name
ORDER BY total_material_cost DESC;
""".strip(),
    "supplier_purchases": """
SELECT supplier_name, city, rating, total_orders, total_purchase_amount
FROM vw_supplier_purchases
ORDER BY total_purchase_amount DESC;
""".strip(),
    "low_stock_materials": """
SELECT material_name, category, unit, stock_qty, reorder_level, shortage_qty, supplier_name, supplier_phone
FROM vw_material_stock_alert
ORDER BY shortage_qty DESC;
""".strip(),
    "worker_count_per_project": """
SELECT p.project_name, p.status, COUNT(pw.worker_id) AS worker_count
FROM projects p
LEFT JOIN project_workers pw ON p.project_id = pw.project_id
GROUP BY p.project_id, p.project_name, p.status
ORDER BY worker_count DESC;
""".strip(),
"overdue_tasks": """
SELECT t.task_id, p.project_name, t.task_name,
       COALESCE(w.full_name, 'Unassigned') AS worker_name,
       t.priority, t.status, t.due_date,
       (CURRENT_DATE - t.due_date) AS days_overdue
FROM tasks t
INNER JOIN projects p ON t.project_id = p.project_id
LEFT JOIN workers w ON t.assigned_worker_id = w.worker_id
WHERE t.status <> 'Completed' AND t.due_date < CURRENT_DATE
ORDER BY days_overdue DESC;
""".strip(),
    "avg_completion": """
SELECT COUNT(*) AS total_projects,
       ROUND(AVG(completion_pct), 1) AS avg_completion_pct,
       COALESCE(SUM(budget), 0) AS total_budget
FROM projects;
""".strip(),
}


DASHBOARD_BUNDLE_SQL = """
SELECT json_build_object(
    'summary_kpi', COALESCE(
        (SELECT row_to_json(x) FROM (
            SELECT COUNT(*) AS total_projects,
                   ROUND(AVG(completion_pct), 1) AS avg_completion_pct,
                   COALESCE(SUM(budget), 0) AS total_budget
            FROM projects
        ) x),
        '{"total_projects": 0, "avg_completion_pct": 0, "total_budget": 0}'::json
    ),
    'total_spend', (SELECT COALESCE(SUM(actual_spend), 0) FROM vw_budget_vs_actual),
    'projects_by_status', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT status, COUNT(*) AS project_count, SUM(budget) AS total_budget
            FROM projects
            GROUP BY status
            ORDER BY project_count DESC
        ) x),
        '[]'::json
    ),
    'budget_vs_actual', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT project_name, budget, material_spend, labor_spend, actual_spend, budget_variance, budget_utilized_pct
            FROM vw_budget_vs_actual
            ORDER BY budget DESC
        ) x),
        '[]'::json
    ),
    'top5_costliest', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT project_name, status, budget, actual_spend, budget_utilized_pct
            FROM vw_budget_vs_actual
            ORDER BY actual_spend DESC
            LIMIT 5
        ) x),
        '[]'::json
    ),
    'material_consumption', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT p.project_name,
                   COUNT(pm.usage_id) AS usage_entries,
                   COALESCE(SUM(pm.quantity_used * pm.unit_cost_at_use), 0) AS total_material_cost
            FROM projects p
            LEFT JOIN project_materials pm ON p.project_id = pm.project_id
            GROUP BY p.project_id, p.project_name
            ORDER BY total_material_cost DESC
        ) x),
        '[]'::json
    ),
    'supplier_purchases', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT supplier_name, city, rating, total_orders, total_purchase_amount
            FROM vw_supplier_purchases
            ORDER BY total_purchase_amount DESC
        ) x),
        '[]'::json
    ),
    'low_stock_materials', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT material_name, category, unit, stock_qty, reorder_level, shortage_qty, supplier_name, supplier_phone
            FROM vw_material_stock_alert
            ORDER BY shortage_qty DESC
        ) x),
        '[]'::json
    ),
    'worker_count_per_project', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT p.project_name, p.status, COUNT(pw.worker_id) AS worker_count
            FROM projects p
            LEFT JOIN project_workers pw ON p.project_id = pw.project_id
            GROUP BY p.project_id, p.project_name, p.status
            ORDER BY worker_count DESC
        ) x),
        '[]'::json
    ),
    'overdue_tasks', COALESCE(
        (SELECT json_agg(x) FROM (
            SELECT t.task_id, p.project_name, t.task_name,
                   COALESCE(w.full_name, 'Unassigned') AS worker_name,
                   t.priority, t.status, t.due_date,
                   (CURRENT_DATE - t.due_date) AS days_overdue
            FROM tasks t
            INNER JOIN projects p ON t.project_id = p.project_id
            LEFT JOIN workers w ON t.assigned_worker_id = w.worker_id
            WHERE t.status <> 'Completed' AND t.due_date < CURRENT_DATE
            ORDER BY days_overdue DESC
        ) x),
        '[]'::json
    )
) AS payload;
""".strip()


@dashboard_bp.route("/")
def index():
    now = time.monotonic()
    cached = _dashboard_cache["data"]
    if cached is not None and (now - _dashboard_cache["ts"]) < _DASHBOARD_CACHE_TTL:
        payload = cached
    else:
        row = fetch_one(DASHBOARD_BUNDLE_SQL)
        payload = row["payload"] if row and row.get("payload") else {}
        _dashboard_cache["ts"] = now
        _dashboard_cache["data"] = payload

    summary_kpi = payload.get("summary_kpi") or {
        "total_projects": 0,
        "avg_completion_pct": 0,
        "total_budget": 0,
    }
    total_spend = float(payload.get("total_spend") or 0)
    projects_by_status = payload.get("projects_by_status") or []
    budget_vs_actual = payload.get("budget_vs_actual") or []
    top5_costliest = payload.get("top5_costliest") or []
    material_consumption = payload.get("material_consumption") or []
    supplier_purchases = payload.get("supplier_purchases") or []
    low_stock_materials = payload.get("low_stock_materials") or []
    worker_count_per_project = payload.get("worker_count_per_project") or []
    overdue_tasks = payload.get("overdue_tasks") or []

    chart_data: dict[str, list[str] | list[int] | list[float]] = {
        "status_labels": [r["status"] for r in projects_by_status],
        "status_counts": [int(r["project_count"]) for r in projects_by_status],
        "budget_labels": [r["project_name"] for r in budget_vs_actual],
        "budget_values": [float(r["budget"]) / 100000.0 for r in budget_vs_actual],
        "actual_values": [float(r["actual_spend"]) / 100000.0 for r in budget_vs_actual],
        "material_labels": [r["project_name"] for r in material_consumption],
        "material_costs": [float(r["total_material_cost"]) / 100000.0 for r in material_consumption],
        "supplier_labels": [r["supplier_name"] for r in supplier_purchases],
        "supplier_totals": [float(r["total_purchase_amount"]) / 100000.0 for r in supplier_purchases],
        "worker_labels": [r["project_name"] for r in worker_count_per_project],
        "worker_counts": [int(r["worker_count"]) for r in worker_count_per_project],
    }

    return render_template(
        "dashboard.html",
        summary_kpi=summary_kpi,
        total_spend=total_spend,
        projects_by_status=projects_by_status,
        budget_vs_actual=budget_vs_actual,
        top5_costliest=top5_costliest,
        material_consumption=material_consumption,
        supplier_purchases=supplier_purchases,
        low_stock_materials=low_stock_materials,
        worker_count_per_project=worker_count_per_project,
        overdue_tasks=overdue_tasks,
        chart_data=chart_data,
        sql_queries=SQL_QUERIES,
    )