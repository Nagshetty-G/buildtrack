-- ============================================================================
-- BuildTrack - Construction Project & Resource Management (8-Table PostgreSQL)
-- File: sql/queries.sql
-- Purpose: Complete DBMS SQL query showcase (Joins, Subqueries, Aggregates,
--          Clauses, and Views) with comments for Viva preparation
-- ============================================================================

-- ============================================================================
-- SECTION A: JOINS (INNER, LEFT, RIGHT, FULL OUTER, SELF, CROSS)
-- ============================================================================

-- A1. INNER JOIN: List all projects along with their client company and city
SELECT p.project_id, p.project_name, c.client_name, c.company_name, p.location_city, p.budget, p.status
FROM projects p
INNER JOIN clients c ON p.client_id = c.client_id
ORDER BY p.budget DESC;

-- A2. LEFT JOIN: List all projects and their tasks (including projects with zero tasks)
SELECT p.project_name, p.status AS project_status,
       COALESCE(t.task_name, 'No Tasks Added') AS task_name,
       COALESCE(t.status, '-') AS task_status
FROM projects p
LEFT JOIN tasks t ON p.project_id = t.project_id
ORDER BY p.project_name, t.due_date;

-- A3. RIGHT JOIN: List all suppliers and the materials they supply
SELECT s.supplier_id, s.supplier_name, s.city,
       COALESCE(m.material_name, 'No Material Linked') AS material_name, m.stock_qty
FROM materials m
RIGHT JOIN suppliers s ON m.supplier_id = s.supplier_id
ORDER BY s.supplier_name;

-- A4. FULL OUTER JOIN (via UNION for MySQL compatibility; PostgreSQL also supports FULL OUTER JOIN directly)
SELECT w.worker_id, w.full_name, w.skill_trade, pw.project_id, pw.role_on_site
FROM workers w
LEFT JOIN project_workers pw ON w.worker_id = pw.worker_id
UNION
SELECT w.worker_id, w.full_name, w.skill_trade, pw.project_id, pw.role_on_site
FROM workers w
RIGHT JOIN project_workers pw ON w.worker_id = pw.worker_id
ORDER BY worker_id;

-- A5. SELF JOIN: Show each Worker alongside their Site Supervisor
SELECT w.worker_id, w.full_name AS worker_name, w.skill_trade,
       COALESCE(sup.full_name, 'Top Supervisor (No Manager)') AS supervisor_name,
       COALESCE(sup.skill_trade, '-') AS supervisor_trade
FROM workers w
LEFT JOIN workers sup ON w.supervisor_id = sup.worker_id
ORDER BY w.worker_id;

-- A6. CROSS JOIN: Planning Matrix of 'In Progress' projects paired with 'Available' workers
SELECT p.project_name, w.full_name AS available_worker, w.skill_trade, w.daily_wage
FROM projects p
CROSS JOIN workers w
WHERE p.status = 'In Progress' AND w.status = 'Available'
ORDER BY p.project_name, w.full_name;


-- ============================================================================
-- SECTION B: SUBQUERIES (Single-Row, Multi-Row IN/ANY/ALL, Correlated, FROM)
-- ============================================================================

-- B1. Single-Row Subquery: Projects with budget strictly above the average project budget
SELECT project_name, location_city, budget
FROM projects
WHERE budget > (SELECT AVG(budget) FROM projects)
ORDER BY budget DESC;

-- B2. Multi-Row Subquery (IN): Clients who have at least one 'Completed' project
SELECT client_id, client_name, company_name, city
FROM clients
WHERE client_id IN (SELECT DISTINCT client_id FROM projects WHERE status = 'Completed');

-- B3. Multi-Row Subquery (ANY): Workers earning more than ANY Electrician
SELECT full_name, skill_trade, daily_wage
FROM workers
WHERE daily_wage > ANY (SELECT daily_wage FROM workers WHERE skill_trade = 'Electrician')
ORDER BY daily_wage DESC;

-- B4. Multi-Row Subquery (ALL): Materials priced higher than ALL Cement-category materials
SELECT material_name, category, unit_price
FROM materials
WHERE unit_price > ALL (SELECT unit_price FROM materials WHERE category = 'Cement')
ORDER BY unit_price DESC;

-- B5. Correlated Subquery: Workers earning more than the average wage of their own skill trade
SELECT w1.full_name, w1.skill_trade, w1.daily_wage
FROM workers w1
WHERE w1.daily_wage > (
    SELECT AVG(w2.daily_wage) FROM workers w2 WHERE w2.skill_trade = w1.skill_trade
)
ORDER BY w1.skill_trade, w1.daily_wage DESC;

-- B6. Subquery in FROM (Derived Table): Top 5 projects by material consumption spend
SELECT mat_summary.project_id, mat_summary.project_name, mat_summary.total_material_spend
FROM (
    SELECT p.project_id, p.project_name,
           COALESCE(SUM(pm.quantity_used * pm.unit_cost_at_use), 0) AS total_material_spend
    FROM projects p
    LEFT JOIN project_materials pm ON p.project_id = pm.project_id
    GROUP BY p.project_id, p.project_name
) AS mat_summary
ORDER BY mat_summary.total_material_spend DESC
LIMIT 5;


-- ============================================================================
-- SECTION C: AGGREGATES (COUNT, SUM, AVG, MIN, MAX) with GROUP BY & HAVING
-- ============================================================================

-- C1. Project count, total budget, and average completion grouped by status
SELECT status, COUNT(*) AS project_count, SUM(budget) AS total_budget,
       ROUND(AVG(completion_pct), 1) AS avg_completion_pct
FROM projects
GROUP BY status
ORDER BY project_count DESC;

-- C2. Material consumption cost per project (HAVING total > INR 10 Lakhs)
SELECT p.project_name, COUNT(pm.usage_id) AS material_entries,
       SUM(pm.quantity_used * pm.unit_cost_at_use) AS total_material_cost
FROM project_materials pm
INNER JOIN projects p ON pm.project_id = p.project_id
GROUP BY p.project_id, p.project_name
HAVING SUM(pm.quantity_used * pm.unit_cost_at_use) > 1000000
ORDER BY total_material_cost DESC;

-- C3. Skill-wise worker wage statistics (MIN, MAX, AVG, COUNT)
SELECT skill_trade, COUNT(*) AS worker_count,
       MIN(daily_wage) AS min_wage, MAX(daily_wage) AS max_wage,
       ROUND(AVG(daily_wage), 2) AS avg_wage
FROM workers
GROUP BY skill_trade
HAVING COUNT(*) >= 1
ORDER BY avg_wage DESC;


-- ============================================================================
-- SECTION D: CLAUSES (ORDER BY, LIMIT, LIKE, BETWEEN, CASE)
-- ============================================================================

-- D1. LIKE & ORDER BY: Search materials containing 'Cement' or 'Steel'
SELECT material_name, category, unit_price, stock_qty
FROM materials
WHERE material_name LIKE '%Cement%' OR material_name LIKE '%Steel%'
ORDER BY unit_price DESC;

-- D2. BETWEEN: Material usage entries recorded during H1 2026
SELECT pm.usage_id, p.project_name, m.material_name, pm.quantity_used, pm.usage_date
FROM project_materials pm
INNER JOIN projects p ON pm.project_id = p.project_id
INNER JOIN materials m ON pm.material_id = m.material_id
WHERE pm.usage_date BETWEEN '2026-01-01' AND '2026-06-30'
ORDER BY pm.usage_date ASC;

-- D3. CASE: Classify projects into Budget Health tiers
SELECT project_name, budget, actual_spend, budget_utilized_pct,
       CASE
           WHEN budget_utilized_pct > 100 THEN 'Over Budget'
           WHEN budget_utilized_pct >= 80 THEN 'Near Limit (Watch)'
           WHEN budget_utilized_pct >= 40 THEN 'On Track'
           ELSE 'Early Stage'
       END AS budget_health
FROM vw_budget_vs_actual
ORDER BY budget_utilized_pct DESC;

-- D4. Overdue Tasks: Incomplete tasks past their due_date
SELECT t.task_id, p.project_name, t.task_name,
       COALESCE(w.full_name, 'Unassigned') AS worker_name,
       t.priority, t.status, t.due_date,
       (CURRENT_DATE - t.due_date) AS days_overdue
FROM tasks t
INNER JOIN projects p ON t.project_id = p.project_id
LEFT JOIN workers w ON t.assigned_worker_id = w.worker_id
WHERE t.status <> 'Completed' AND t.due_date < CURRENT_DATE
ORDER BY days_overdue DESC
LIMIT 15;


-- ============================================================================
-- SECTION E: QUERYING THE 5 DATABASE VIEWS (Defined in schema_pg.sql)
-- ============================================================================
SELECT * FROM vw_project_summary ORDER BY project_id;
SELECT * FROM vw_budget_vs_actual ORDER BY actual_spend DESC;
SELECT * FROM vw_material_stock_alert ORDER BY shortage_qty DESC;
SELECT * FROM vw_worker_assignments ORDER BY total_wage_earned DESC LIMIT 10;
SELECT * FROM vw_supplier_purchases ORDER BY total_purchase_amount DESC;