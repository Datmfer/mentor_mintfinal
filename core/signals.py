from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from .models import (
    CourseEnrollment, Certificate, SessionBooking, BarterOffer, 
    Message, Review, Notification, MentoringSession
)
from django.contrib.auth import get_user_model
from reportlab.pdfgen import canvas
from django.core.files.base import ContentFile
import io

User = get_user_model()

# Certificate Generation
@receiver(post_save, sender=CourseEnrollment)
def create_certificate(sender, instance, **kwargs):
    if instance.completion_percentage == 100 and not hasattr(instance, 'certificate'):
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer)

        p.drawString(100, 750, f"Certificate of Completion")
        p.drawString(100, 700, f"This is to certify that")
        p.drawString(100, 650, f"{instance.student.get_full_name()}")
        p.drawString(100, 600, f"has successfully completed the course")
        p.drawString(100, 550, f"{instance.course.name}")

        p.showPage()
        p.save()

        buffer.seek(0)
        certificate_file = ContentFile(buffer.getvalue(), f'{instance.student.username}_{instance.course.name}_certificate.pdf')
        Certificate.objects.create(enrollment=instance, certificate_file=certificate_file)
        
        # Notify student about certificate
        Notification.create_notification(
            recipient=instance.student,
            notification_type='course_enrolled',
            message=f'Congratulations! You have completed the course "{instance.course.name}" and earned a certificate.',
            related_object=instance.course
        )

# Session Booking Notifications
@receiver(post_save, sender=SessionBooking)
def notify_session_booking(sender, instance, created, **kwargs):
    if created:
        # Notify expert about new booking
        Notification.create_notification(
            recipient=instance.session.expert,
            notification_type='session_booked',
            message=f'New booking for your session "{instance.session.topic}" by {instance.student.get_full_name()}.',
            related_object=instance.session
        )
        
        # Send confirmation to student
        Notification.create_notification(
            recipient=instance.student,
            notification_type='session_booked',
            message=f'Your booking for "{instance.session.topic}" is confirmed for {instance.session.start_time.strftime("%B %d, %Y at %I:%M %p")}.',
            related_object=instance.session
        )

# Barter Offer Notifications
@receiver(post_save, sender=BarterOffer)
def notify_new_barter_offer(sender, instance, created, **kwargs):
    if created:
        Notification.create_notification(
            recipient=instance.student,
            notification_type='barter_offer',
            message=f'Your barter offer "{instance.offered_skill}" has been created successfully!',
            related_object=instance
        )

@receiver(post_save, sender=Message)
def notify_new_message(sender, instance, created, **kwargs):
    if created and not instance.is_read:
        Notification.create_notification(
            recipient=instance.recipient,
            notification_type='message_received',
            message=f'New message from {instance.sender.get_full_name()}: {instance.subject}',
            related_object=instance
        )

@receiver(post_save, sender=Review)
def notify_new_review(sender, instance, created, **kwargs):
    if created:
        if instance.course:
            # Notify course instructors
            for expert in instance.course.related_experts.all():
                Notification.create_notification(
                    recipient=expert,
                    notification_type='review_received',
                    message=f'New review received for course "{instance.course.name}" by {instance.student.get_full_name()}',
                    related_object=instance
                )
        elif instance.expert:
            # Notify expert
            Notification.create_notification(
                recipient=instance.expert,
                notification_type='review_received',
                message=f'New review received from {instance.student.get_full_name()}',
                related_object=instance
            )

# Session Reminders (to be called by a scheduled task)
def send_session_reminders():
    """Send reminders for upcoming sessions"""
    upcoming_sessions = SessionBooking.objects.filter(
        session__start_time__gt=timezone.now(),
        session__start_time__lte=timezone.now() + timedelta(hours=24),
        notified_about_reminder=False
    )
    
    for booking in upcoming_sessions:
        # Notify student
        Notification.create_notification(
            recipient=booking.student,
            notification_type='session_reminder',
            message=f'Reminder: Your session "{booking.session.topic}" is coming up on {booking.session.start_time.strftime("%B %d at %I:%M %p")}.',
            related_object=booking.session
        )
        
        # Notify expert
        Notification.create_notification(
            recipient=booking.session.expert,
            notification_type='session_reminder',
            message=f'Reminder: You have a session "{booking.session.topic}" with {booking.student.get_full_name()} on {booking.session.start_time.strftime("%B %d at %I:%M %p")}.',
            related_object=booking.session
        )
        
        booking.notified_about_reminder = True
        booking.save()
