# BuildTrack – DBMS Micro-Project Report & Viva Guide (Compact 8-Table 3NF)

## 1. ER Diagram (Mermaid)

```mermaid
erDiagram
    CLIENTS ||--o{ PROJECTS : commissions
    WORKERS ||--o{ WORKERS : supervises
    PROJECTS ||--o{ TASKS : contains
    WORKERS ||--o{ TASKS : executes
    SUPPLIERS ||--o{ MATERIALS : supplies
    PROJECTS ||--o{ PROJECT_WORKERS : assigns
    WORKERS ||--o{ PROJECT_WORKERS : works_on
    PROJECTS ||--o{ PROJECT_MATERIALS : consumes
    MATERIALS ||--o{ PROJECT_MATERIALS : used_in

    CLIENTS {
        int client_id PK
        varchar client_name
        varchar company_name
        varchar email UK
        varchar phone UK
        varchar city
        varchar state
        varchar gst_number UK
    }
    PROJECTS {
        int project_id PK
        varchar project_name
        int client_id FK
        varchar location_city
        date start_date
        date end_date
        decimal budget
        varchar status
        tinyint completion_pct
    }
    WORKERS {
        int worker_id PK
        varchar full_name
        varchar skill_trade
        varchar phone UK
        decimal daily_wage
        varchar city
        tinyint experience_years
        varchar status
        int supervisor_id FK
    }
    SUPPLIERS {
        int supplier_id PK
        varchar supplier_name
        varchar contact_person
        varchar phone UK
        varchar email UK
        varchar city
        varchar gst_number UK
        decimal rating
    }
    MATERIALS {
        int material_id PK
        varchar material_name UK
        varchar category
        varchar unit
        decimal unit_price
        decimal stock_qty
        decimal reorder_level
        int supplier_id FK
    }
    TASKS {
        int task_id PK
        int project_id FK
        varchar task_name
        int assigned_worker_id FK
        varchar priority
        varchar status
        date start_date
        date due_date
        tinyint progress_pct
    }
    PROJECT_WORKERS {
        int assignment_id PK
        int project_id FK
        int worker_id FK
        varchar role_on_site
        date assigned_date
        int days_worked
    }
    PROJECT_MATERIALS {
        int usage_id PK
        int project_id FK
        int material_id FK
        decimal quantity_used
        decimal unit_cost_at_use
        date usage_date
        varchar notes
    }
```

### Relationships & Cardinalities
1. **CLIENTS → PROJECTS (1:N):** One client commissions many projects (`ON DELETE RESTRICT`).
2. **WORKERS → WORKERS (1:N, Recursive):** A site supervisor oversees multiple workers (`ON DELETE SET NULL`), supporting the `SELF JOIN`.
3. **PROJECTS → TASKS (1:N):** Each project contains multiple tasks (`ON DELETE CASCADE`).
4. **WORKERS → TASKS (1:N):** One worker can execute multiple tasks (`ON DELETE SET NULL`).
5. **SUPPLIERS → MATERIALS (1:N):** One supplier supplies multiple materials (`ON DELETE RESTRICT`).
6. **PROJECTS ↔ WORKERS (M:N → `PROJECT_WORKERS`):** Junction table with `UNIQUE(project_id, worker_id)` (`ON DELETE CASCADE` on project, `RESTRICT` on worker).
7. **PROJECTS ↔ MATERIALS (M:N → `PROJECT_MATERIALS`):** Junction table storing `quantity_used` and historical `unit_cost_at_use` (`ON DELETE CASCADE` on project, `RESTRICT` on material).

## 2. Normalization (UNF → 1NF → 2NF → 3NF)
- **UNF:** Flat sheet `Construction_Sheet(project_id, project_name, budget, client_id, client_name, client_city, {worker_id, full_name, skill_trade, daily_wage, days_worked}, {material_id, material_name, unit_price, qty_used, supplier_id, supplier_name})` contains repeating groups.
- **1NF:** Eliminate repeating groups; composite key `(project_id, worker_id, material_id)`.
- **2NF:** Remove partial dependencies into `projects`, `workers`, `project_workers`, `materials`, and `project_materials`.
- **3NF:** Remove transitive dependencies (`project_id → client_id → client_*` and `material_id → supplier_id → supplier_*`) into `clients` and `suppliers`, plus `tasks`.
- **Final 8 Tables in 3NF:** `clients`, `projects`, `workers`, `suppliers`, `materials`, `tasks`, `project_workers`, `project_materials`.

## 3. Sample CRUD Test Checklist
1. **Clients – Create & Unique Check:** Add a client, then try adding another with the same email → blocked with friendly duplicate error.
2. **Clients – FK Restrict:** Try deleting a client that owns projects → blocked cleanly (`ON DELETE RESTRICT`).
3. **Projects – Date Validation:** Try creating a project with `end_date < start_date` → rejected.
4. **Projects – Assign Worker:** Open Project → Manage → Assign a worker → inserts into `project_workers` and updates `workers.status`.
5. **Projects – Log Material Usage:** Log quantity > `stock_qty` → blocked; log valid quantity → inserts into `project_materials` and decrements `materials.stock_qty` atomically.
6. **Workers – Filter:** Filter by `skill_trade` and `status`.
7. **Materials – Low Stock Filter:** Toggle "Low Stock Only" → shows items where `stock_qty <= reorder_level`.
8. **Tasks – Overdue Filter:** Toggle "Overdue Only" → shows incomplete tasks past `due_date`.
9. **Suppliers – FK Restrict:** Try deleting a supplier linked to materials → blocked cleanly.
10. **Dashboard – View SQL:** Click "View SQL" on any card/chart to inspect the live SQL query/view.

## 4. 10 Likely Viva Questions & Answers
1. **Why raw SQL instead of an ORM?** Keeps DDL, DML, joins, subqueries, and views directly visible and explainable during the viva.
2. **How do you prevent SQL Injection?** Every query in `db.py` and `routes/*.py` uses `%s` parameterized placeholders passed separately to `cursor.execute()`.
3. **Why use junction tables (`project_workers`, `project_materials`)?** To resolve M:N relationships into 1:N pairs without violating 1NF.
4. **How is actual spend calculated without a separate `payments` table?** `vw_budget_vs_actual` dynamically sums material consumption (`quantity_used * unit_cost_at_use`) plus labor wages (`days_worked * daily_wage`), keeping the schema compact while eliminating duplicate financial data.
5. **Why store `unit_cost_at_use` in `project_materials`?** Preserves historical cost at consumption time even if `materials.unit_price` changes later.
6. **Explain `ON DELETE RESTRICT` vs `CASCADE` vs `SET NULL`.** `RESTRICT` protects parents with active history (`clients`, `suppliers`); `CASCADE` cleans up dependent child rows (`tasks`, assignments on deleted projects); `SET NULL` preserves records when an optional reference (`supervisor_id`, `assigned_worker_id`) is removed.
7. **How is `FULL OUTER JOIN` done in MySQL?** Via `LEFT JOIN ... UNION RIGHT JOIN ...` (Query A4 in `sql/queries.sql`).
8. **Where is `SELF JOIN` used?** `workers.supervisor_id` references `workers.worker_id` (Query A5).
9. **How is stock deduction kept ACID-safe?** `log_material_usage()` locks the material row with `SELECT ... FOR UPDATE`, inserts usage, decrements `stock_qty`, and commits atomically (or rolls back on error).
10. **Difference between `WHERE` and `HAVING`?** `WHERE` filters rows before `GROUP BY`; `HAVING` filters aggregated groups after `GROUP BY` (Query C2).

## 5. DBMS Requirement → Implementation Mapping

| DBMS Requirement | Implemented In |
|------------------|----------------|
| 8-Table 3NF Schema & Constraints | `sql/schema.sql` |
| M:N Junction Tables | `project_workers`, `project_materials` |
| Realistic Indian Data (INR) | `sql/data.sql` |
| All 6 Joins (INNER, LEFT, RIGHT, FULL via UNION, SELF, CROSS) | `sql/queries.sql` (Section A) |
| Subqueries (Single, IN/ANY/ALL, Correlated, FROM) | `sql/queries.sql` (Section B) |
| Aggregates + GROUP BY + HAVING | `sql/queries.sql` (Section C) & `routes/dashboard.py` |
| Clauses (ORDER BY, LIMIT, LIKE, BETWEEN, CASE) | `sql/queries.sql` (Section D) |
| 5 Database Views | `sql/schema.sql` (`vw_*`) |
| Parameterized Queries & FK Error Handling | `db.py` & `routes/*.py` |
| Analytics Dashboard + View SQL Toggles | `routes/dashboard.py` & `templates/dashboard.html` |
