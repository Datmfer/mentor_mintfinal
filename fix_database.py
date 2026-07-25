import os
import sys
import sqlite3
from pathlib import Path

# Add the project root to the Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mentormint.settings')

# Import Django after setting up the environment
import django
django.setup()

from django.conf import settings

def fix_database():
    """Check and fix database configuration."""
    print("=== Database Configuration Check ===")
    
    # Get database settings
    db = settings.DATABASES['default']
    db_path = Path(db['NAME']).resolve()
    
    print(f"Database path: {db_path}")
    print(f"Database exists: {db_path.exists()}")
    
    # Create database directory if it doesn't exist
    db_dir = db_path.parent
    if not db_dir.exists():
        print(f"Creating database directory: {db_dir}")
        db_dir.mkdir(parents=True, exist_ok=True)
    
    # Create database file if it doesn't exist
    if not db_path.exists():
        print("Creating new database file...")
        try:
            # Create an empty SQLite database
            conn = sqlite3.connect(str(db_path))
            conn.close()
            print(f"Successfully created database at {db_path}")
        except Exception as e:
            print(f"Error creating database: {e}")
            return False
    
    # Check if we can connect to the database
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT sqlite_version()")
        version = cursor.fetchone()[0]
        print(f"SQLite version: {version}")
        conn.close()
        return True
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return False

def run_migrations():
    """Run Django migrations."""
    print("\n=== Running Migrations ===")
    from django.core.management import call_command
    
    try:
        print("Making migrations...")
        call_command('makemigrations')
        
        print("\nApplying migrations...")
        call_command('migrate')
        
        print("\nMigrations completed successfully!")
        return True
    except Exception as e:
        print(f"Error running migrations: {e}")
        return False

def create_superuser():
    """Create a superuser if one doesn't exist."""
    print("\n=== Creating Superuser ===")
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    try:
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            print("Created superuser: admin / admin123")
        else:
            print("Superuser 'admin' already exists.")
        return True
    except Exception as e:
        print(f"Error creating superuser: {e}")
        return False

if __name__ == "__main__":
    print("=== Database Setup Utility ===\n")
    
    # Fix database file
    if not fix_database():
        print("\nFailed to set up database. Please check the error messages above.")
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        print("\nFailed to run migrations. Please check the error messages above.")
        sys.exit(1)
    
    # Create superuser
    if not create_superuser():
        print("\nFailed to create superuser. You can create one manually later.")
    
    print("\n=== Setup Complete ===")
    print("You can now run the development server with: python manage.py runserver")
