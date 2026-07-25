from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from core.models import SessionBooking, Notification
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

User = get_user_model()

class Command(BaseCommand):
    help = 'Sends reminder notifications for upcoming mentoring sessions'

    def handle(self, *args, **options):
        # Get all sessions starting in the next 24 hours that haven't been notified yet
        now = timezone.now()
        upcoming_sessions = SessionBooking.objects.filter(
            session__start_time__gt=now,
            session__start_time__lte=now + timezone.timedelta(hours=24),
            notified_about_reminder=False
        ).select_related('session__expert', 'student')

        count = 0
        for booking in upcoming_sessions:
            try:
                # Send notification to student
                Notification.objects.create(
                    recipient=booking.student,
                    notification_type='session_reminder',
                    message=f'Reminder: Your mentoring session "{booking.session.topic}" is coming up soon!',
                    related_object_id=booking.id,
                    related_content_type='sessionbooking'
                )

                # Send notification to expert
                Notification.objects.create(
                    recipient=booking.session.expert,
                    notification_type='session_reminder',
                    message=f'Reminder: Your mentoring session "{booking.session.topic}" with {booking.student.username} is coming up soon!',
                    related_object_id=booking.id,
                    related_content_type='sessionbooking'
                )

                # Send email to student
                self.send_reminder_email(booking, booking.student, booking.session.expert)
                
                # Send email to expert
                self.send_reminder_email(booking, booking.session.expert, booking.student, is_expert=True)
                
                # Mark as notified
                booking.notified_about_reminder = True
                booking.save(update_fields=['notified_about_reminder'])
                
                count += 1
                
            except Exception as e:
                self.stderr.write(self.style.ERROR(f'Error sending reminder for booking {booking.id}: {str(e)}'))

        self.stdout.write(self.style.SUCCESS(f'Successfully sent {count} session reminders'))
    
    def send_reminder_email(self, booking, recipient, other_party, is_expert=False):
        """Send a reminder email about an upcoming session"""
        subject = f'Reminder: Upcoming Mentoring Session - {booking.session.topic}'
        
        context = {
            'recipient': recipient,
            'other_party': other_party,
            'booking': booking,
            'is_expert': is_expert,
            'session': booking.session,
            'site_name': 'MentorMint',
            'protocol': 'https' if settings.USE_HTTPS else 'http',
            'domain': settings.DOMAIN,
        }
        
        # Render HTML email
        html_message = render_to_string('emails/session_reminder.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient.email],
            html_message=html_message,
            fail_silently=False,
        )
