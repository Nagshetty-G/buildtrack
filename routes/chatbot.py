"""
routes/chatbot.py - Rule-based + Live SQL Chatbot for BuildTrack.
Answers natural-language questions by querying Neon PostgreSQL directly.
"""

from typing import Any, cast

from flask import Blueprint, request, jsonify
from collections.abc import Callable

from db import fetch_all as _fetch_all_impl, fetch_one as _fetch_one_impl

chatbot_bp = Blueprint("chatbot", __name__)

_fetch_all_db = cast(Callable[..., Any], _fetch_all_impl)
_fetch_one_db = cast(Callable[..., Any], _fetch_one_impl)


def fetch_all(query: str, params: Any = None) -> list[dict[str, Any]]:
    """Normalize the database helper's loose return type to a row list."""
    result = _fetch_all_db(query, params)
    if isinstance(result, list):
        return cast(list[dict[str, Any]], result)
    if isinstance(result, dict):
        return [cast(dict[str, Any], result)]
    return []


def fetch_one(query: str, params: Any = None) -> dict[str, Any] | None:
    """Normalize the database helper's loose return type to one row."""
    result = _fetch_one_db(query, params)
    if isinstance(result, dict):
        return cast(dict[str, Any], result)
    if isinstance(result, list) and result:
        return cast(dict[str, Any], result[0])
    return None


def inr(val: Any) -> str:
    if val is None:
        return "₹0"
    n = int(round(float(val)))
    s = str(abs(n))
    sign = "-" if n < 0 else ""
    if len(s) <= 3:
        return f"{sign}₹{s}"
    last3, rest = s[-3:], s[:-3]
    parts: list[str] = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return f"{sign}₹{','.join(parts)},{last3}"


@chatbot_bp.route("/ask", methods=["POST"])
def ask():
    raw_data = request.get_json(silent=True)
    data = cast(dict[str, Any], raw_data) if isinstance(raw_data, dict) else {}
    message = data.get("message")
    msg = message.strip() if isinstance(message, str) else ""
    q = msg.lower()

    if not q:
        return jsonify({"reply": "Ask me about projects, budgets, low-stock materials, overdue tasks, workers, or suppliers!"})

    # 1. Greetings / Help
    if any(w in q for w in ["hello", "hi", "hey", "help"]):
        return jsonify({
            "reply": (
                "Hi! I'm the BuildTrack Assistant. Try asking:\n"
                "• Low stock materials\n"
                "• Overdue tasks\n"
                "• Budget summary\n"
                "• Top costliest projects\n"
                "• Available workers\n"
                "• Top suppliers\n"
                "• Status of <project or city name>"
            )
        })

    # 2. Low-stock materials
    if "low stock" in q or "reorder" in q or "shortage" in q:
        rows = fetch_all(
            "SELECT material_name, stock_qty, reorder_level, unit, supplier_name "
            "FROM vw_material_stock_alert ORDER BY shortage_qty DESC"
        )
        if not rows:
            return jsonify({"reply": "All materials are currently above their reorder levels!"})
        lines = [
            f"• {r['material_name']}: {r['stock_qty']} {r['unit']} left (reorder at {r['reorder_level']}) — {r['supplier_name']}"
            for r in rows
        ]
        return jsonify({"reply": f"Found {len(rows)} low-stock materials:\n" + "\n".join(lines)})

    # 3. Overdue tasks
    if "overdue" in q or "delayed" in q or "late task" in q:
        rows = fetch_all(
            """
            SELECT t.task_name, p.project_name, t.due_date, (CURRENT_DATE - t.due_date) AS days_overdue
            FROM tasks t
            INNER JOIN projects p ON t.project_id = p.project_id
            WHERE t.status <> 'Completed' AND t.due_date < CURRENT_DATE
            ORDER BY days_overdue DESC LIMIT 6
            """
        )
        if not rows:
            return jsonify({"reply": "Great news—there are no overdue tasks right now!"})
        lines = [
            f"• {r['task_name']} ({r['project_name']}) — {r['days_overdue']} days overdue"
            for r in rows
        ]
        return jsonify({"reply": f"Top {len(rows)} overdue tasks:\n" + "\n".join(lines)})

    # 4. Top costliest projects
    if "costliest" in q or "expensive" in q or "top project" in q:
        rows = fetch_all(
            "SELECT project_name, actual_spend, budget, budget_utilized_pct "
            "FROM vw_budget_vs_actual ORDER BY actual_spend DESC LIMIT 5"
        )
        lines = [
            f"• {r['project_name']}: {inr(r['actual_spend'])} spent / {inr(r['budget'])} ({r['budget_utilized_pct']}%)"
            for r in rows
        ]
        return jsonify({"reply": "Top 5 costliest projects:\n" + "\n".join(lines)})

    # 5. Overall Budget & Spend summary
    if "budget" in q or "spend" in q or "cost" in q or "summary" in q:
        row = fetch_one(
            """
            SELECT COUNT(*) AS total_projects,
                   COALESCE(SUM(budget), 0) AS total_budget,
                   COALESCE(SUM(actual_spend), 0) AS total_spend,
                   COALESCE(SUM(budget_variance), 0) AS remaining
            FROM vw_budget_vs_actual
            """
        )
        if row is None:
            return jsonify({"reply": "Portfolio Budget Summary (0 projects):\n• Total Budget: ₹0\n• Total Actual Spend: ₹0\n• Remaining Budget: ₹0"})
        return jsonify({
            "reply": (
                f"Portfolio Budget Summary ({row['total_projects']} projects):\n"
                f"• Total Budget: {inr(row['total_budget'])}\n"
                f"• Total Actual Spend: {inr(row['total_spend'])}\n"
                f"• Remaining Budget: {inr(row['remaining'])}"
            )
        })

    # 6. Available workers / Worker counts
    if "worker" in q or "labour" in q or "labor" in q or "mason" in q or "electrician" in q:
        if "available" in q:
            rows = fetch_all(
                "SELECT full_name, skill_trade, daily_wage, city FROM workers WHERE status = 'Available' ORDER BY daily_wage ASC"
            )
            if not rows:
                return jsonify({"reply": "No workers are currently marked as Available."})
            lines = [f"• {r['full_name']} ({r['skill_trade']}, {r['city']}) — {inr(r['daily_wage'])}/day" for r in rows]
            return jsonify({"reply": f"Available workers ({len(rows)}):\n" + "\n".join(lines)})
        counts = fetch_all("SELECT status, COUNT(*) AS cnt FROM workers GROUP BY status")
        summary = ", ".join(f"{r['status']}: {r['cnt']}" for r in counts)
        return jsonify({"reply": f"Workforce breakdown → {summary}. Ask 'available workers' to list free workers."})

    # 7. Suppliers
    if "supplier" in q or "vendor" in q:
        rows = fetch_all(
            "SELECT supplier_name, city, total_purchase_amount FROM vw_supplier_purchases ORDER BY total_purchase_amount DESC LIMIT 5"
        )
        lines = [f"• {r['supplier_name']} ({r['city']}): {inr(r['total_purchase_amount'])}" for r in rows]
        return jsonify({"reply": "Top 5 suppliers by material usage value:\n" + "\n".join(lines)})

    # 8. Dynamic search by Project Name or City
    term = q
    for prefix in ["status of ", "about ", "project ", "projects in ", "show ", "find "]:
        if term.startswith(prefix):
            term = term[len(prefix):].strip()
    matches = fetch_all(
        """
        SELECT project_name, client_company, location_city, status, completion_pct, budget, worker_count
        FROM vw_project_summary
        WHERE project_name ILIKE %s OR location_city ILIKE %s OR client_company ILIKE %s
        LIMIT 5
        """,
        (f"%{term}%", f"%{term}%", f"%{term}%"),
    )
    if matches:
        lines = [
            f"• {r['project_name']} ({r['location_city']}) — {r['status']}, {r['completion_pct']}% done, Budget {inr(r['budget'])}, {r['worker_count']} workers"
            for r in matches
        ]
        return jsonify({"reply": "Matching projects:\n" + "\n".join(lines)})

    return jsonify({
        "reply": "I didn't find an exact match for that. Try asking about 'budget summary', 'low stock materials', 'overdue tasks', 'available workers', 'top suppliers', or a project/city name (e.g., 'Pune')."
    })