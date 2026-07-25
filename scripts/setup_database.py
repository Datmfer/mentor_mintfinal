import os
import sys
from pathlib import Path

import django


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def setup_database():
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

    try:
        from core.models import SkillCategory

        categories = [
            ('Programming', 'Software development and programming languages', 'code'),
            ('Design', 'Graphic and web design', 'paint-brush'),
            ('Language', 'Language learning and tutoring', 'language'),
            ('Music', 'Music lessons and instruments', 'music'),
            ('Fitness', 'Fitness training and coaching', 'dumbbell'),
        ]

        for name, desc, icon in categories:
            SkillCategory.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'icon': icon},
            )

        print(f"Created {len(categories)} skill categories.")
    except Exception as exc:
        print(f"Error creating skill categories: {exc}")
        return False

    return True


if __name__ == "__main__":
    print("=== Setting up MentorMint Database ===\n")
    if setup_database():
        print("\n=== Database Setup Completed Successfully ===")
        print("You can now run the development server with: python manage.py runserver")
    else:
        print("\n=== Database Setup Failed ===")
        sys.exit(1)
