import os
import sys
import django

def setup_database():
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mentormint.settings')
    django.setup()
    
    from django.db import connection
    from django.core.management import call_command
    
    # Database path
    db_path = os.path.join(os.getcwd(), 'mentor_mint.db')
    print(f"Database path: {db_path}")
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("Removed existing database file.")
        except Exception as e:
            print(f"Error removing database file: {e}")
            return False
    
    # Create new database file
    try:
        with open(db_path, 'w') as f:
            f.write('')  # Create empty file
        print("Created new database file.")
    except Exception as e:
        print(f"Error creating database file: {e}")
        return False
    
    # Run migrations
    try:
        print("Running migrations...")
        call_command('migrate', '--noinput')
        print("Migrations completed successfully.")
    except Exception as e:
        print(f"Error running migrations: {e}")
        return False
    
    # Create superuser
    try:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            print("Created superuser: admin / admin123")
        else:
            print("Superuser 'admin' already exists.")
    except Exception as e:
        print(f"Error creating superuser: {e}")
        return False
    
    # Create sample skill categories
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
                defaults={'description': desc, 'icon': icon}
            )
        
        print(f"Created {len(categories)} skill categories.")
        
    except Exception as e:
        print(f"Error creating skill categories: {e}")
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
