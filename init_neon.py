import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("DATABASE_URL")
assert url, "DATABASE_URL is missing in .env!"

conn = psycopg2.connect(url)
conn.autocommit = True
cur = conn.cursor()

# 1. Run PostgreSQL schema
with open("sql/schema_pg.sql", "r", encoding="utf-8") as f:
    cur.execute(f.read())
print("Schema and views created!")

# 2. Run sample data (skipping MySQL's 'USE buildtrack_db;' line)
with open("sql/data.sql", "r", encoding="utf-8") as f:
    data_sql = f.read().replace("USE buildtrack_db;", "")
cur.execute(data_sql)
print("Sample data loaded successfully!")

cur.close()
conn.close()