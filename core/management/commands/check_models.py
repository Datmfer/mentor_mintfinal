from django.core.management.base import BaseCommand
from django.db import connection
from core.models import SkillCategory

class Command(BaseCommand):
    help = 'Check database connection and SkillCategory model'

    def handle(self, *args, **options):
        self.stdout.write("=== Checking Database Connection ===")
        
        # Check database connection
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT sqlite_version()")
                version = cursor.fetchone()
                self.stdout.write(self.style.SUCCESS(f"SQLite version: {version[0]}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Database connection error: {e}"))
            return
        
        # Check if migrations have been applied
        try:
            from django.db.migrations.recorder import MigrationRecorder
            recorder = MigrationRecorder(connection)
            applied_migrations = recorder.applied_migrations()
            self.stdout.write(f"Applied migrations: {len(applied_migrations)}")
            
            # Check if our migration is applied
            core_migrations = [m for m in applied_migrations if m[0] == 'core']
            self.stdout.write(f"Core migrations: {len(core_migrations)}")
            
            # Check if SkillCategory table exists
            with connection.cursor() as cursor:
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='core_skillcategory';")
                if cursor.fetchone():
                    self.stdout.write(self.style.SUCCESS("core_skillcategory table exists"))
                else:
                    self.stdout.write(self.style.ERROR("core_skillcategory table does not exist"))
                    return
                    
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error checking migrations: {e}"))
            return
        
        # Try to access SkillCategory model
        self.stdout.write("\n=== Checking SkillCategory Model ===")
        try:
            count = SkillCategory.objects.count()
            self.stdout.write(self.style.SUCCESS(f"Found {count} skill categories"))
            
            if count > 0:
                self.stdout.write("\nSample skill categories:")
                for cat in SkillCategory.objects.all()[:5]:
                    self.stdout.write(f"- {cat.name} (ID: {cat.id}, Icon: {cat.icon})")
            
            # Try to create a test category
            test_cat, created = SkillCategory.objects.get_or_create(
                name="Test Category",
                defaults={'description': 'Test category', 'icon': 'test'}
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS("Successfully created test category"))
                test_cat.delete()
                self.stdout.write("Test category cleaned up")
            else:
                self.stdout.write("Test category already exists")
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error accessing SkillCategory model: {e}"))
            import traceback
            self.stdout.write(traceback.format_exc())
