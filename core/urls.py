from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from . import views, views_barter, views_notifications, views_career, views_profile, views_admin
from .views_notifications import NotificationListView, mark_notification_read, clear_notifications

urlpatterns = [
    # Static pages
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    
    # Notifications
    path('notifications/', NotificationListView.as_view(), name='notifications'),
    path('notifications/mark-read/', mark_notification_read, name='mark_all_notifications_read'),
    path('notifications/clear/', clear_notifications, name='clear_notifications'),
    path('notifications/<int:notification_id>/read/', mark_notification_read, name='mark_notification_read'),
    # Messaging
    path('inbox/', views.inbox, name='inbox'),
    path('messenger/', views.inbox, name='messenger'),
    path('start-conversation/', views.start_conversation, name='start_conversation'),
    path('conversation/<int:conversation_id>/', views.conversation_detail, name='conversation_detail'),
    path('conversation/<int:conversation_id>/accept/', views.accept_conversation_request, name='accept_conversation'),
    path('conversation/<int:conversation_id>/decline/', views.decline_conversation_request, name='decline_conversation'),
    path('send-message/', views.send_message, name='send_message'),
    path('messages/mark-all-read/', views.mark_all_messages_read, name='mark_all_messages_read'),
    path('messages/delete/<int:message_id>/', views.delete_message, name='delete_message'),
    path('sessions/create/', views.create_mentoring_session, name='create_mentoring_session'),
    path('sessions/', views.mentoring_session_list, name='mentoring_session_list'),
    path('sessions/book/<int:session_id>/', views.book_session, name='book_session'),
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/expert/', views.expert_dashboard, name='expert_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/<int:course_id>/', views.course_detail, name='course_detail'),
    path('courses/<int:course_id>/review/', views.add_review, name='add_review'),
    path('mentors/', views.mentor_index, name='mentor_index'),
    path('mentors/<int:mentor_id>/', views.mentor_profile, name='mentor_profile'),
    
    # Barter system URLs with namespace
    path('barter/', include('core.barter_urls', namespace='barter')),

    # Course management
    path('courses/manage/', views.manage_courses, name='manage_courses'),
    path('courses/create/', views.create_course, name='create_course'),
    path('courses/<int:course_id>/update/', views.update_course, name='update_course'),
    path('courses/<int:course_id>/delete/', views.delete_course, name='delete_course'),

    # Profile management
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # Password management
    path('password_change/', auth_views.PasswordChangeView.as_view(template_name='registration/password_change_form.html'), name='password_change'),
    path('password_change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='registration/password_change_done.html'), name='password_change_done'),
    
    # Career guidance
    path('career/', views_career.career_guidance, name='career_guidance'),
    path('career/assessment/', views_career.career_assessment, name='career_assessment'),
    path('career/recommendations/', views_career.get_career_recommendations, name='get_career_recommendations'),
    
    # Enhanced profile
    path('profile/enhanced/', views_profile.enhanced_profile, name='enhanced_profile'),
    
    # Admin URLs
    path('admin-dashboard/', views_admin.admin_dashboard, name='admin_dashboard'),
    path('manage/models/', views_admin.admin_models, name='admin_models'),
    path('manage/users/', views_admin.admin_user_list, name='admin_user_list'),
    path('manage/users/add/', views_admin.admin_user_add, name='admin_user_add'),
    path('manage/users/<int:pk>/', views_admin.admin_user_detail, name='admin_user_detail'),
    path('manage/users/<int:pk>/edit/', views_admin.admin_user_edit, name='admin_user_edit'),
    path('manage/users/<int:pk>/delete/', views_admin.admin_user_delete, name='admin_user_delete'),
    path('manage/courses/', views_admin.admin_course_list, name='admin_course_list'),
    path('manage/courses/add/', views_admin.admin_course_add, name='admin_course_add'),
    path('manage/courses/<int:pk>/', views_admin.admin_course_detail, name='admin_course_detail'),
    path('manage/barters/', views_admin.admin_barter_list, name='admin_barter_list'),
    path('manage/barters/<int:pk>/delete/', views_admin.admin_barter_delete, name='admin_barter_delete'),
    path('manage/enrollments/', views_admin.admin_enrollment_list, name='admin_enrollment_list'),
    path('manage/messages/', views_admin.admin_message_list, name='admin_message_list'),
    path('manage/notifications/', views_admin.admin_notification_list, name='admin_notification_list'),
    path('manage/bulk-action/', views_admin.admin_bulk_action, name='admin_bulk_action'),
    path('manage/analytics/', views_admin.admin_analytics, name='admin_analytics'),
    path('profile/', views_profile.enhanced_profile, name='my_profile'),
    path('analytics/', views_profile.learning_analytics, name='learning_analytics'),
    
    # Authentication URLs
    path('password_reset/', PasswordResetView.as_view(template_name='registration/password_reset_form.html', email_template_name='registration/password_reset_email.html'), name='password_reset'),
    path('password_reset/done/', PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),
]
