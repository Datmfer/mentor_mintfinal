import os
import django

def setup_initial_data():
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mentormint.settings')
    django.setup()
    
    from django.contrib.auth import get_user_model
    from core.models import SkillCategory
    
    # Create superuser
    User = get_user_model()
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Created superuser: admin / admin123")
    else:
        print("Superuser 'admin' already exists.")
    
    # Create sample skill categories
    skill_categories = [
        ('Programming', 'Software development and programming languages', 'code'),
        ('Design', 'Graphic and web design', 'paint-brush'),
        ('Language', 'Language learning and tutoring', 'language'),
        ('Music', 'Music lessons and instruments', 'music'),
        ('Fitness', 'Fitness training and coaching', 'dumbbell'),
    ]
    
    created_count = 0
    for name, description, icon in skill_categories:
        _, created = SkillCategory.objects.get_or_create(
            name=name,
            defaults={'description': description, 'icon': icon}
        )
        if created:
            created_count += 1
    
    print(f"Created {created_count} new skill categories.")
    
    # Display all skill categories
    print("\nCurrent skill categories in the database:")
    for category in SkillCategory.objects.all():
        print(f"- {category.name} (ID: {category.id}, Icon: {category.icon})")

if __name__ == "__main__":
    print("=== Setting Up Initial Data ===")
    setup_initial_data()
    print("\nSetup complete!")
