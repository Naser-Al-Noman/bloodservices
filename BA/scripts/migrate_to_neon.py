import sqlite3
import psycopg2
import os
import sys
from dotenv import load_dotenv

# Load .env file automatically
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

# Ensure models can be imported to run init_db()
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models import init_db

def migrate():
    database_url = os.getenv('DATABASE_URL')
    if not database_url or "user:password@ep-cool-name" in database_url:
        print("\n[!] Please set your actual Neon database connection string in your .env file:")
        print("    DATABASE_URL=postgresql://<user>:<password>@<ep-hostname>.neon.tech/<dbname>?sslmode=require\n")
        sys.exit(1)

    print("Initializing PostgreSQL database tables if missing...")
    init_db()

    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    sqlite_db_path = os.getenv('DB_PATH', os.path.join(os.path.dirname(__file__), '..', 'zDB.sqlite3'))
    if not os.path.exists(sqlite_db_path):
        print(f"SQLite database file '{sqlite_db_path}' not found. Nothing to migrate.")
        return

    print(f"Connecting to SQLite DB at {sqlite_db_path}...")
    sq_conn = sqlite3.connect(sqlite_db_path)
    sq_cur = sq_conn.cursor()

    print("Connecting to Neon PostgreSQL...")
    pg_conn = psycopg2.connect(database_url)
    pg_cur = pg_conn.cursor()

    # Define tables and columns
    tables = [
        ("admin", ["admin_name", "admin_email", "pass"]),
        ("user_list", ["username", "name", "contact", "email", "pass", "age", "blood_group", "NID", "gender", "police_station", "city"]),
        ("donor_list", ["username", "previous_donation", "approver_hospital"]),
        ("trusted_hospitals", ["hospital_name", "hospital_mail", "hotline", "location"]),
        ("blood_requests", ["request_id", "request_by", "name", "age", "blood_group", "quantity", "hospital_unit", "hospital_name", "date_needed", "contact", "reason", "responders"]),
        ("campaigns", ["campaign_id", "venue", "start_date", "end_date"]),
        ("reports", ["report_no", "reported_by", "donor_contact", "report_box"]),
        ("request_respond", ["response_id", "b_request_id", "d_respond_id", "bags", "donation_dt"])
    ]

    for table_name, cols in tables:
        try:
            sq_cur.execute(f"SELECT {', '.join(cols)} FROM {table_name}")
            rows = sq_cur.fetchall()
            if not rows:
                print(f"Table '{table_name}' is empty in SQLite.")
                continue

            col_names = ", ".join(cols)
            placeholders = ", ".join(["%s"] * len(cols))
            insert_sql = f"INSERT INTO {table_name} ({col_names}) VALUES ({placeholders}) ON CONFLICT DO NOTHING"

            pg_cur.executemany(insert_sql, rows)
            pg_conn.commit()
            print(f"Migrated {len(rows)} records into '{table_name}'.")
        except Exception as e:
            pg_conn.rollback()
            print(f"Error migrating table '{table_name}': {e}")

    # Reset sequences for auto-increment columns in Postgres
    seq_tables = [
        ("blood_requests", "request_id"),
        ("campaigns", "campaign_id"),
        ("reports", "report_no"),
        ("request_respond", "response_id")
    ]

    for table, pk in seq_tables:
        try:
            pg_cur.execute(f"SELECT setval(pg_get_serial_sequence('{table}', '{pk}'), COALESCE(max({pk}), 1)) FROM {table};")
            pg_conn.commit()
        except Exception as e:
            pg_conn.rollback()

    sq_conn.close()
    pg_conn.close()
    print("Migration completed successfully!")

if __name__ == '__main__':
    migrate()
