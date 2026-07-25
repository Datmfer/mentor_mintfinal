import os
import sys
from pathlib import Path

import django


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def reset_database():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mentormint.settings')
    django.setup()

    from django.conf import settings
    from django.core.management import call_command

    db_path = Path(settings.DATABASES['default']['NAME'])
    print(f"Database path: {db_path}")

    if db_path.exists():
        try:
            db_path.unlink()
            print("Removed existing database file.")
        except Exception as exc:
            print(f"Error removing database file: {exc}")
            return False

    try:
        db_path.touch(exist_ok=False)
        print("Created new database file.")
    except Exception as exc:
        print(f"Error creating database file: {exc}")
        return False

    try:
        print("Running migrations...")
        call_command('migrate', '--noinput')
        print("Migrations completed successfully.")
    except Exception as exc:
        print(f"Error running migrations: {exc}")
        return False

    try:
        from django.contrib.auth import get_user_model

        User = get_user_model()
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            print("Created superuser: admin / admin123")
        else:
            print("Superuser 'admin' already exists.")
    except Exception as exc:
        print(f"Error creating superuser: {exc}")
        return False

    return True


if __name__ == "__main__":
    print("=== Resetting MentorMint Database ===\n")
    if reset_database():
        print("\n=== Database Reset Completed Successfully ===")
    else:
        print("\n=== Database Reset Failed ===")
        sys.exit(1)
