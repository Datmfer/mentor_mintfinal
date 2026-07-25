from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Notification

User = get_user_model()

class Command(BaseCommand):
    help = 'Test the notification system by creating a test notification'

    def handle(self, *args, **options):
        # Get the first user (or specify a username/email)
        user = User.objects.first()
        
        if not user:
            self.stdout.write(self.style.ERROR('No users found in the database. Please create a user first.'))
            return
            
        # Create a test notification
        notification = Notification.objects.create(
            recipient=user,
            notification_type='session_reminder',
            message='This is a test notification. Your session is coming up soon!',
            is_read=False
        )
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created test notification for {user.username}'))
        self.stdout.write(self.style.SUCCESS(f'Notification ID: {notification.id}'))
        self.stdout.write(self.style.SUCCESS(f'Message: {notification.message}'))
