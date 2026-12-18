DROP VIEW IF EXISTS vw_supplier_purchases;
DROP VIEW IF EXISTS vw_worker_assignments;
DROP VIEW IF EXISTS vw_material_stock_alert;
DROP VIEW IF EXISTS vw_budget_vs_actual;
DROP VIEW IF EXISTS vw_project_summary;

DROP TABLE IF EXISTS project_materials;
DROP TABLE IF EXISTS project_workers;
DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS materials;
DROP TABLE IF EXISTS suppliers;
DROP TABLE IF EXISTS workers;
DROP TABLE IF EXISTS projects;
DROP TABLE IF EXISTS clients;

CREATE TABLE clients (
    client_id     SERIAL PRIMARY KEY,
    client_name   VARCHAR(100) NOT NULL,
    company_name  VARCHAR(120) NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    phone         VARCHAR(20)  NOT NULL UNIQUE,
    city          VARCHAR(60)  NOT NULL,
    state         VARCHAR(60)  NOT NULL,
    gst_number    VARCHAR(20)  UNIQUE,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE projects (
    project_id      SERIAL PRIMARY KEY,
    project_name    VARCHAR(150)  NOT NULL,
    client_id       INT           NOT NULL REFERENCES clients(client_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    location_city   VARCHAR(80)   NOT NULL,
    start_date      DATE          NOT NULL,
    end_date        DATE          NOT NULL,
    budget          DECIMAL(14,2) NOT NULL CHECK (budget > 0),
    status          VARCHAR(20)   NOT NULL DEFAULT 'Planning'
                    CHECK (status IN ('Planning', 'In Progress', 'On Hold', 'Completed', 'Cancelled')),
    completion_pct  SMALLINT      NOT NULL DEFAULT 0 CHECK (completion_pct BETWEEN 0 AND 100),
    CHECK (end_date >= start_date)
);

CREATE TABLE workers (
    worker_id        SERIAL PRIMARY KEY,
    full_name        VARCHAR(100)  NOT NULL,
    skill_trade      VARCHAR(60)   NOT NULL,
    phone            VARCHAR(20)   NOT NULL UNIQUE,
    daily_wage       DECIMAL(10,2) NOT NULL CHECK (daily_wage > 0),
    city             VARCHAR(60)   NOT NULL,
    experience_years SMALLINT      NOT NULL DEFAULT 0 CHECK (experience_years >= 0),
    status           VARCHAR(20)   NOT NULL DEFAULT 'Available'
                     CHECK (status IN ('Available', 'Assigned', 'On Leave')),
    supervisor_id    INT           NULL REFERENCES workers(worker_id) ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE TABLE suppliers (
    supplier_id    SERIAL PRIMARY KEY,
    supplier_name  VARCHAR(120) NOT NULL,
    contact_person VARCHAR(100) NOT NULL,
    phone          VARCHAR(20)  NOT NULL UNIQUE,
    email          VARCHAR(120) NOT NULL UNIQUE,
    city           VARCHAR(60)  NOT NULL,
    gst_number     VARCHAR(20)  UNIQUE,
    rating         DECIMAL(2,1) NOT NULL DEFAULT 4.0 CHECK (rating BETWEEN 1.0 AND 5.0)
);

CREATE TABLE materials (
    material_id    SERIAL PRIMARY KEY,
    material_name  VARCHAR(120)  NOT NULL UNIQUE,
    category       VARCHAR(60)   NOT NULL,
    unit           VARCHAR(30)   NOT NULL,
    unit_price     DECIMAL(10,2) NOT NULL CHECK (unit_price > 0),
    stock_qty      DECIMAL(12,2) NOT NULL DEFAULT 0.00 CHECK (stock_qty >= 0),
    reorder_level  DECIMAL(12,2) NOT NULL DEFAULT 50.00 CHECK (reorder_level >= 0),
    supplier_id    INT           NOT NULL REFERENCES suppliers(supplier_id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE tasks (
    task_id            SERIAL PRIMARY KEY,
    project_id         INT          NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE ON UPDATE CASCADE,
    task_name          VARCHAR(150) NOT NULL,
    assigned_worker_id INT          NULL REFERENCES workers(worker_id) ON DELETE SET NULL ON UPDATE CASCADE,
    priority           VARCHAR(20)  NOT NULL DEFAULT 'Medium' CHECK (priority IN ('Low', 'Medium', 'High', 'Critical')),
    status             VARCHAR(20)  NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'In Progress', 'Completed', 'Delayed')),
    start_date         DATE         NOT NULL,
    due_date           DATE         NOT NULL,
    progress_pct       SMALLINT     NOT NULL DEFAULT 0 CHECK (progress_pct BETWEEN 0 AND 100),
    CHECK (due_date >= start_date)
);

CREATE TABLE project_workers (
    assignment_id SERIAL PRIMARY KEY,
    project_id    INT         NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE ON UPDATE CASCADE,
    worker_id     INT         NOT NULL REFERENCES workers(worker_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    role_on_site  VARCHAR(80) NOT NULL,
    assigned_date DATE        NOT NULL,
    days_worked   INT         NOT NULL DEFAULT 0 CHECK (days_worked >= 0),
    UNIQUE (project_id, worker_id)
);

CREATE TABLE project_materials (
    usage_id         SERIAL PRIMARY KEY,
    project_id       INT           NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE ON UPDATE CASCADE,
    material_id      INT           NOT NULL REFERENCES materials(material_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    quantity_used    DECIMAL(12,2) NOT NULL CHECK (quantity_used > 0),
    unit_cost_at_use DECIMAL(10,2) NOT NULL CHECK (unit_cost_at_use > 0),
    usage_date       DATE          NOT NULL,
    notes            VARCHAR(200)  NULL
);

CREATE VIEW vw_project_summary AS
SELECT p.project_id, p.project_name, c.company_name AS client_company,
       p.location_city, p.start_date, p.end_date, p.budget, p.status, p.completion_pct,
       (SELECT COUNT(*) FROM project_workers pw WHERE pw.project_id = p.project_id) AS worker_count,
       (SELECT COUNT(*) FROM tasks t WHERE t.project_id = p.project_id) AS total_tasks,
       (SELECT COUNT(*) FROM tasks t WHERE t.project_id = p.project_id AND t.status = 'Completed') AS completed_tasks
FROM projects p
INNER JOIN clients c ON p.client_id = c.client_id;

CREATE VIEW vw_budget_vs_actual AS
SELECT p.project_id, p.project_name, p.status, p.budget,
       COALESCE((SELECT SUM(pm.quantity_used * pm.unit_cost_at_use) FROM project_materials pm WHERE pm.project_id = p.project_id), 0.00) AS material_spend,
       COALESCE((SELECT SUM(pw.days_worked * w.daily_wage) FROM project_workers pw INNER JOIN workers w ON pw.worker_id = w.worker_id WHERE pw.project_id = p.project_id), 0.00) AS labor_spend,
       (
         COALESCE((SELECT SUM(pm.quantity_used * pm.unit_cost_at_use) FROM project_materials pm WHERE pm.project_id = p.project_id), 0.00) +
         COALESCE((SELECT SUM(pw.days_worked * w.daily_wage) FROM project_workers pw INNER JOIN workers w ON pw.worker_id = w.worker_id WHERE pw.project_id = p.project_id), 0.00)
       ) AS actual_spend,
       (
         p.budget - (
           COALESCE((SELECT SUM(pm.quantity_used * pm.unit_cost_at_use) FROM project_materials pm WHERE pm.project_id = p.project_id), 0.00) +
           COALESCE((SELECT SUM(pw.days_worked * w.daily_wage) FROM project_workers pw INNER JOIN workers w ON pw.worker_id = w.worker_id WHERE pw.project_id = p.project_id), 0.00)
         )
       ) AS budget_variance,
       ROUND(
         CASE WHEN p.budget > 0 THEN (
           (
             COALESCE((SELECT SUM(pm.quantity_used * pm.unit_cost_at_use) FROM project_materials pm WHERE pm.project_id = p.project_id), 0.00) +
             COALESCE((SELECT SUM(pw.days_worked * w.daily_wage) FROM project_workers pw INNER JOIN workers w ON pw.worker_id = w.worker_id WHERE pw.project_id = p.project_id), 0.00)
           ) / p.budget
         ) * 100 ELSE 0 END, 2
       ) AS budget_utilized_pct
FROM projects p;

CREATE VIEW vw_material_stock_alert AS
SELECT m.material_id, m.material_name, m.category, m.unit, m.stock_qty, m.reorder_level,
       (m.reorder_level - m.stock_qty) AS shortage_qty, m.unit_price,
       s.supplier_name, s.phone AS supplier_phone
FROM materials m
INNER JOIN suppliers s ON m.supplier_id = s.supplier_id
WHERE m.stock_qty <= m.reorder_level;

CREATE VIEW vw_worker_assignments AS
SELECT pw.assignment_id, p.project_id, p.project_name, p.location_city,
       w.worker_id, w.full_name AS worker_name, w.skill_trade,
       pw.role_on_site, pw.assigned_date, pw.days_worked, w.daily_wage,
       (pw.days_worked * w.daily_wage) AS total_wage_earned
FROM project_workers pw
INNER JOIN projects p ON pw.project_id = p.project_id
INNER JOIN workers w ON pw.worker_id = w.worker_id;

CREATE VIEW vw_supplier_purchases AS
SELECT s.supplier_id, s.supplier_name, s.city, s.rating,
       COUNT(pm.usage_id) AS total_orders,
       COALESCE(SUM(pm.quantity_used * pm.unit_cost_at_use), 0.00) AS total_purchase_amount
FROM suppliers s
LEFT JOIN materials m ON s.supplier_id = m.supplier_id
LEFT JOIN project_materials pm ON m.material_id = pm.material_id
GROUP BY s.supplier_id, s.supplier_name, s.city, s.rating;