import os
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / 'mentor_mint.db'


def verify_database():
    print(f"Checking database at: {DB_PATH}")

    if not DB_PATH.exists():
        print("Error: Database file does not exist.")
        return False

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='django_migrations';")
        if not cursor.fetchone():
            print("Error: django_migrations table not found. Have you run migrations?")
            return False

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='core_skillcategory';")
        if not cursor.fetchone():
            print("Error: core_skillcategory table not found. The migration may not have been applied.")
            return False

        cursor.execute("SELECT COUNT(*) FROM core_skillcategory;")
        count = cursor.fetchone()[0]
        print(f"Found {count} skill categories in the database.")

        if count > 0:
            print("\nSample skill categories:")
            cursor.execute("SELECT * FROM core_skillcategory LIMIT 5;")
            for row in cursor.fetchall():
                print(f"- ID: {row[0]}, Name: {row[1]}, Icon: {row[3] if len(row) > 3 else 'N/A'}")

        conn.close()
        return True
    except Exception as exc:
        print(f"Error accessing database: {exc}")
        return False


if __name__ == "__main__":
    print("=== Database Verification ===")
    success = verify_database()
    print("\nVerification successful!" if success else "\nVerification failed!")
