from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    UserProfile, Course, BarterOffer, CourseEnrollment, Certificate, Badge, 
    AwardedBadge, MentoringSession, SessionBooking, Review, Notification, 
    Message, SkillCategory, Tag, BarterMessage, BarterRating
)

@admin.register(UserProfile)
class UserProfileAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'location', 'date_joined')
    list_filter = ('role', 'location', 'date_joined')
    search_fields = ('username', 'email', 'skills')
    fieldsets = UserAdmin.fieldsets + (
        ('Profile Info', {'fields': ('role', 'profile_picture', 'skills', 'location', 'individual_fee', 'group_fee')}),
    )

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration', 'fee')
    search_fields = ('name', 'description')
    filter_horizontal = ('related_experts',)

@admin.register(BarterOffer)
class BarterOfferAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'offered_skill', 'requested_skill', 'status', 'created_at')
    list_filter = ('status', 'offered_skill_category', 'requested_skill_category', 'created_at')
    search_fields = ('title', 'offered_skill', 'requested_skill', 'description')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')
    search_fields = ('name',)

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'notification_type', 'message', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'message')

admin.site.register(CourseEnrollment)
admin.site.register(Certificate)
admin.site.register(Badge)
admin.site.register(AwardedBadge)
admin.site.register(MentoringSession)
admin.site.register(SessionBooking)
admin.site.register(Review)
admin.site.register(Message)
admin.site.register(BarterMessage)
admin.site.register(BarterRating)
