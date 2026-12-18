# BuildTrack – Construction Project & Resource Management

A complete, beginner-friendly DBMS college micro-project built with **Python Flask**, **MySQL (raw SQL via `mysql-connector-python`, no ORM)**, **Bootstrap 5**, **Jinja2**, and **Chart.js**.

## Prerequisites
- **Python 3.10+**
- **MySQL Server 8.0+** (or XAMPP / MySQL Workbench)

## Step-by-Step Setup & Run Instructions

### 1. Create the MySQL Database & Load Sample Data
Open MySQL Command Line Client (or MySQL Workbench) and run:

```sql
SOURCE path/to/buildtrack/sql/schema.sql;
SOURCE path/to/buildtrack/sql/data.sql;
```

Or from PowerShell / Command Prompt (Windows):
```powershell
mysql -u root -p < sql\schema.sql
mysql -u root -p < sql\data.sql
```

Or from macOS / Linux terminal:
```bash
mysql -u root -p < sql/schema.sql
mysql -u root -p < sql/data.sql
```

*(Optional)* To test all standalone viva queries (joins, subqueries, aggregates, views):
```powershell
mysql -u root -p < sql\queries.sql
```

### 2. Create a Python Virtual Environment & Install Packages
**Windows (PowerShell):**
```powershell
cd buildtrack
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
cd buildtrack
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure MySQL Credentials
Copy `.env.example` to `.env` and update `MYSQL_USER` and `MYSQL_PASSWORD`:

```powershell
copy .env.example .env
```

Edit `.env`:
```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_actual_mysql_password
MYSQL_DATABASE=buildtrack_db
FLASK_SECRET_KEY=buildtrack-dev-secret-key
```

### 4. Run the Flask Application
```powershell
python app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

## Key Viva Highlights
- Click **View SQL** on any Dashboard card or chart to reveal the live SQL query / View powering it.
- Click **Manage** on any Project to assign workers (`project_workers`), log material usage (`project_materials` with atomic stock deduction), and record expenses (`payments`).
- Try deleting a Client with active projects or a Supplier with linked materials to demonstrate graceful **Foreign Key (`ON DELETE RESTRICT`)** error handling.
- Full ER Diagram, Normalization (UNF → 3NF), CRUD Test Checklist, 10 Viva Q&As, and DBMS Mapping Table are in `docs/DBMS_PROJECT_REPORT.md`.
