from django.contrib.auth.models import AbstractUser
from django.db import models

class UserProfile(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('student', 'Student'),
        ('expert', 'Expert'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    skills = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=100, blank=True)
    individual_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    group_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    @property
    def unread_notifications_count(self):
        """Return count of unread notifications for this user"""
        return self.notifications.filter(is_read=False).count()
        
    def get_unread_notifications(self, limit=5):
        """Get unread notifications for this user"""
        return self.notifications.filter(is_read=False).order_by('-created_at')[:limit]
        
    def get_recent_notifications(self, limit=5):
        """Get recent notifications (both read and unread)"""
        return self.notifications.all().order_by('-created_at')[:limit]

class Course(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    duration = models.CharField(max_length=50)
    duration_hours = models.PositiveIntegerField(default=10, help_text='Duration in hours')
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    related_experts = models.ManyToManyField(UserProfile, related_name='courses_taught', limit_choices_to={'role': 'expert'})
    image = models.ImageField(upload_to='course_images/', blank=True, null=True)

    def __str__(self):
        return self.name

class CourseEnrollment(models.Model):
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='enrollments', limit_choices_to={'role': 'student'})
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completion_percentage = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f'{self.student.username} enrolled in {self.course.name}'

class Certificate(models.Model):
    enrollment = models.OneToOneField(CourseEnrollment, on_delete=models.CASCADE)
    issued_at = models.DateTimeField(auto_now_add=True)
    certificate_file = models.FileField(upload_to='certificates/')

    def __str__(self):
        return f"Certificate for {self.enrollment}"

class Badge(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='badges/')

    def __str__(self):
        return self.name

class AwardedBadge(models.Model):
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    awarded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.student.username} awarded {self.badge.name}'

class MentoringSession(models.Model):
    expert = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='mentoring_sessions', limit_choices_to={'role': 'expert'})
    topic = models.CharField(max_length=255)
    description = models.TextField()
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.topic} by {self.expert.username}'

class SessionBooking(models.Model):
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='booked_sessions', limit_choices_to={'role': 'student'})
    session = models.ForeignKey(MentoringSession, on_delete=models.CASCADE, related_name='bookings')
    booked_at = models.DateTimeField(auto_now_add=True)
    notified_about_reminder = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'session')
        ordering = ['-booked_at']

    def __str__(self):
        return f'{self.student.username} booked {self.session.topic}'

class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='reviews_given', limit_choices_to={'role': 'student'})
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='reviews', null=True, blank=True)
    expert = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='reviews_received', null=True, blank=True, limit_choices_to={'role': 'expert'})
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        if self.course:
            return f'Review by {self.student.username} for {self.course.name}'
        return f'Review by {self.student.username} for {self.expert.username}'

class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('session_booked', 'Session Booked'),
        ('session_reminder', 'Session Reminder'),
        ('barter_offer', 'Barter Offer'),
        ('barter_accepted', 'Barter Accepted'),
        ('message_received', 'New Message'),
        ('course_enrolled', 'Course Enrollment'),
        ('review_received', 'New Review'),
    )
    
    recipient = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    related_object_id = models.PositiveIntegerField(null=True, blank=True)
    related_content_type = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
        ]

    def __str__(self):
        return f'{self.notification_type} - {self.recipient.username}'
        
    def get_absolute_url(self):
        """Return URL to the related object or notifications list"""
        from django.urls import reverse
        
        try:
            if not self.related_object_id or not self.related_content_type:
                return reverse('notifications')
            
            # Map content types to their detail URLs
            if self.related_content_type == 'sessionbooking':
                return reverse('session_detail', args=[self.related_object_id])
            elif self.related_content_type == 'barteroffer':
                return reverse('barter_detail', args=[self.related_object_id])
            elif self.related_content_type == 'message':
                return reverse('message_detail', args=[self.related_object_id])
        except Exception as e:
            # If any error occurs (like related object doesn't exist), fall back to notifications list
            pass
            
        # Default to notifications list
        return reverse('notifications')
        
    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
        
    @classmethod
    def create_notification(cls, recipient, notification_type, message, related_object=None):
        """Helper method to create a notification"""
        notification = cls(
            recipient=recipient,
            notification_type=notification_type,
            message=message,
            is_read=False
        )
        
        if related_object:
            notification.related_object_id = related_object.id
            notification.related_content_type = related_object.__class__.__name__.lower()
            
        notification.save()
        return notification

class Conversation(models.Model):
    REQUEST_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]
    
    participants = models.ManyToManyField(UserProfile, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    request_status = models.CharField(max_length=20, choices=REQUEST_STATUS_CHOICES, default='pending')
    requester = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='conversation_requests')
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        usernames = [user.username for user in self.participants.all()]
        return f'Conversation: {", ".join(usernames)}'
    
    def get_other_participant(self, user):
        return self.participants.exclude(id=user.id).first()
    
    def get_latest_message(self):
        return self.messages.order_by('-sent_at').first()

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sent_messages')
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['sent_at']

    def __str__(self):
        return f'Message from {self.sender.username} in conversation {self.conversation.id}'

class SkillCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Font Awesome icon class')
    
    class Meta:
        verbose_name_plural = 'Skill Categories'
        
    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    category = models.ForeignKey(SkillCategory, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return self.name

class BarterOffer(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('pending', 'Pending Match'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('closed', 'Closed'),
    ]
    
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='barter_offers', limit_choices_to={'role': 'student'})
    title = models.CharField(max_length=200, help_text='A short title for your barter offer')
    description = models.TextField(help_text='Detailed description of what you\'re offering and looking for')
    
    # Skills
    offered_skill = models.CharField(max_length=255)
    offered_skill_category = models.ForeignKey(SkillCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='offered_skills')
    requested_skill = models.CharField(max_length=255)
    requested_skill_category = models.ForeignKey(SkillCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='requested_skills')
    
    # Metadata
    tags = models.ManyToManyField(Tag, blank=True, help_text='Tags to help others find your offer')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    
    # Time commitment
    estimated_hours = models.PositiveIntegerField(default=1, help_text='Estimated time commitment in hours')
    flexible_timing = models.BooleanField(default=True, help_text='Are you flexible with the timing?')
    
    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    matched_with = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='barter_matches')
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Verification
    requires_verification = models.BooleanField(default=False, help_text='Require skill verification for this offer')
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['offered_skill_category', 'requested_skill_category']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.student.username}'s offer"
    
    @property
    def is_active(self):
        return self.status in ['open', 'pending', 'in_progress']
    
    def get_matching_offers(self):
        """Find other offers that could be a match for this one"""
        return BarterOffer.objects.filter(
            status='open',
            offered_skill__icontains=self.requested_skill,
            requested_skill__icontains=self.offered_skill
        ).exclude(student=self.student)


class BarterMessage(models.Model):
    """Messages between users regarding a specific barter offer"""
    barter_offer = models.ForeignKey(BarterOffer, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='barter_messages_sent')
    recipient = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='barter_messages_received')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    parent_message = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='replies')
    is_counter_offer = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender.username} -> {self.recipient.username} re: {self.barter_offer.title}"


class BarterRating(models.Model):
    """Ratings for completed barters"""
    RATING_CHOICES = [
        (1, '1 - Poor'),
        (2, '2 - Fair'),
        (3, '3 - Good'),
        (4, '4 - Very Good'),
        (5, '5 - Excellent'),
    ]
    
    barter_offer = models.OneToOneField(BarterOffer, on_delete=models.CASCADE, related_name='rating')
    rater = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='ratings_given')
    rated_user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='ratings_received')
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('barter_offer', 'rater')
    
    def __str__(self):
        return f"{self.rating} stars - {self.rater.username} to {self.rated_user.username}"
