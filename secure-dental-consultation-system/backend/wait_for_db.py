import time
import os
import psycopg2

db_url = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/secure_dental_db")

# Parse connection params from database URL
if db_url.startswith("postgresql+psycopg2://"):
    db_url = db_url.replace("postgresql+psycopg2://", "postgresql://")

print("Waiting for PostgreSQL database...")
for i in range(30):
    try:
        conn = psycopg2.connect(db_url)
        conn.close()
        print("Database is ready! Continuing...")
        exit(0)
    except psycopg2.OperationalError as e:
        print(f"Database connection attempt {i+1}/30 failed: {e}. Retrying in 2 seconds...")
        time.sleep(2)

print("Timeout waiting for database connection. Exiting.")
exit(1)
