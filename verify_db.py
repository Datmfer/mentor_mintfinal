import os
import sqlite3

def verify_database():
    # Check if database file exists
    db_path = 'mentor_mint.db'
    print(f"Checking database at: {os.path.abspath(db_path)}")
    
    if not os.path.exists(db_path):
        print("Error: Database file does not exist.")
        return False
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if django_migrations table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='django_migrations';")
        if not cursor.fetchone():
            print("Error: django_migrations table not found. Have you run migrations?")
            return False
        
        # Check if core_skillcategory table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='core_skillcategory';")
        if not cursor.fetchone():
            print("Error: core_skillcategory table not found. The migration may not have been applied.")
            return False
        
        # Count records in core_skillcategory
        cursor.execute("SELECT COUNT(*) FROM core_skillcategory;")
        count = cursor.fetchone()[0]
        print(f"Found {count} skill categories in the database.")
        
        # Show first few records if any exist
        if count > 0:
            print("\nSample skill categories:")
            cursor.execute("SELECT * FROM core_skillcategory LIMIT 5;")
            for row in cursor.fetchall():
                print(f"- ID: {row[0]}, Name: {row[1]}, Icon: {row[3] if len(row) > 3 else 'N/A'}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error accessing database: {e}")
        return False

if __name__ == "__main__":
    print("=== Database Verification ===")
    success = verify_database()
    print("\nVerification successful!" if success else "\nVerification failed!")
