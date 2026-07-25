from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth import get_user_model
from .models import *
from .forms_admin import *
import json

User = get_user_model()

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Enhanced admin dashboard with comprehensive statistics"""
    context = {
        'total_users': User.objects.count(),
        'total_courses': Course.objects.count(),
        'total_barters': BarterOffer.objects.count(),
        'total_enrollments': CourseEnrollment.objects.count(),
        'total_messages': Message.objects.count(),
        'total_notifications': Notification.objects.count(),
        'active_courses': Course.objects.count(),
        'pending_approvals': BarterOffer.objects.filter(status='pending').count(),
        'recent_users': User.objects.order_by('-date_joined')[:5],
        'recent_courses': Course.objects.order_by('-id')[:5],
        'recent_barters': BarterOffer.objects.order_by('-created_at')[:5],
    }
    return render(request, 'dashboards/admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_models(request):
    """Model management overview"""
    context = {
        'total_users': User.objects.count(),
        'total_courses': Course.objects.count(),
        'total_barters': BarterOffer.objects.count(),
        'total_enrollments': CourseEnrollment.objects.count(),
        'total_messages': Message.objects.count(),
        'total_notifications': Notification.objects.count(),
    }
    return render(request, 'admin/admin_models.html', context)

# User Management Views
@login_required
@user_passes_test(is_admin)
def admin_user_list(request):
    """List all users with search and filtering"""
    users = User.objects.all().order_by('-date_joined')
    
    # Search functionality
    search = request.GET.get('search')
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    # Role filtering
    role_filter = request.GET.get('role')
    if role_filter:
        users = users.filter(role=role_filter)
    
    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'role_filter': role_filter,
        'roles': User.ROLE_CHOICES,
    }
    return render(request, 'admin/user_list.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_detail(request, pk):
    """View user details"""
    user = get_object_or_404(User, pk=pk)
    context = {
        'user_obj': user,
        'enrollments': CourseEnrollment.objects.filter(student=user),
        'barter_offers': BarterOffer.objects.filter(student=user),
        'messages_sent': Message.objects.filter(sender=user).count(),
        'messages_received': Message.objects.filter(recipient=user).count(),
    }
    return render(request, 'admin/user_detail.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_edit(request, pk):
    """Edit user"""
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.username} updated successfully.')
            return redirect('admin_user_detail', pk=user.pk)
    else:
        form = AdminUserEditForm(instance=user)
    
    context = {'form': form, 'user_obj': user}
    return render(request, 'admin/user_form.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_add(request):
    """Add new user"""
    if request.method == 'POST':
        form = AdminUserCreateForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User {user.username} created successfully.')
            return redirect('admin_user_detail', pk=user.pk)
    else:
        form = AdminUserCreateForm()
    
    context = {'form': form, 'action': 'Add'}
    return render(request, 'admin/user_form.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_delete(request, pk):
    """Delete user"""
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted successfully.')
        return redirect('admin_user_list')
    
    context = {'user_obj': user}
    return render(request, 'admin/user_confirm_delete.html', context)

# Course Management Views
@login_required
@user_passes_test(is_admin)
def admin_course_list(request):
    """List all courses"""
    courses = Course.objects.all().order_by('-id')
    
    search = request.GET.get('search')
    if search:
        courses = courses.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )
    
    paginator = Paginator(courses, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
    }
    return render(request, 'admin/course_list.html', context)

@login_required
@user_passes_test(is_admin)
def admin_course_add(request):
    """Add new course"""
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save()
            messages.success(request, f'Course "{course.name}" created successfully!')
            return redirect('admin_course_list')
    else:
        form = CourseForm()
    
    context = {'form': form, 'action': 'Add'}
    return render(request, 'admin/course_form.html', context)

@login_required
@user_passes_test(is_admin)
def admin_course_detail(request, pk):
    """View course details"""
    course = get_object_or_404(Course, pk=pk)
    context = {
        'course': course,
        'enrollments': CourseEnrollment.objects.filter(course=course),
        'enrollment_count': CourseEnrollment.objects.filter(course=course).count(),
    }
    return render(request, 'admin/course_detail.html', context)

# Barter Management Views
@login_required
@user_passes_test(is_admin)
def admin_barter_list(request):
    """List all barter offers"""
    barters = BarterOffer.objects.all().order_by('-created_at')
    
    search = request.GET.get('search')
    if search:
        barters = barters.filter(
            Q(offered_skill__icontains=search) |
            Q(requested_skill__icontains=search) |
            Q(description__icontains=search)
        )
    
    status_filter = request.GET.get('status')
    if status_filter:
        barters = barters.filter(status=status_filter)
    
    paginator = Paginator(barters, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'status_filter': status_filter,
        'status_choices': BarterOffer.STATUS_CHOICES,
    }
    return render(request, 'admin/barter_list.html', context)

@login_required
@user_passes_test(is_admin)
def admin_barter_delete(request, pk):
    """Delete barter offer"""
    barter = get_object_or_404(BarterOffer, pk=pk)
    
    if request.method == 'POST':
        barter_title = barter.title if hasattr(barter, 'title') else f"Barter #{barter.pk}"
        barter.delete()
        messages.success(request, f'Barter offer "{barter_title}" deleted successfully!')
        return redirect('admin_barter_list')
    
    context = {'barter': barter}
    return render(request, 'admin/barter_confirm_delete.html', context)

# Enrollment Management Views
@login_required
@user_passes_test(is_admin)
def admin_enrollment_list(request):
    """List all enrollments"""
    enrollments = CourseEnrollment.objects.all().order_by('-enrollment_date')
    
    search = request.GET.get('search')
    if search:
        enrollments = enrollments.filter(
            Q(student__username__icontains=search) |
            Q(course__title__icontains=search)
        )
    
    paginator = Paginator(enrollments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
    }
    return render(request, 'admin/enrollment_list.html', context)

# Message Management Views
@login_required
@user_passes_test(is_admin)
def admin_message_list(request):
    """List all messages"""
    messages_qs = Message.objects.all().order_by('-timestamp')
    
    search = request.GET.get('search')
    if search:
        messages_qs = messages_qs.filter(
            Q(sender__username__icontains=search) |
            Q(recipient__username__icontains=search) |
            Q(content__icontains=search)
        )
    
    paginator = Paginator(messages_qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
    }
    return render(request, 'admin/message_list.html', context)

# Notification Management Views
@login_required
@user_passes_test(is_admin)
def admin_notification_list(request):
    """List all notifications"""
    notifications = Notification.objects.all().order_by('-created_at')
    
    search = request.GET.get('search')
    if search:
        notifications = notifications.filter(
            Q(user__username__icontains=search) |
            Q(message__icontains=search)
        )
    
    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
    }
    return render(request, 'admin/notification_list.html', context)

# Bulk Actions
@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def admin_bulk_action(request):
    """Handle bulk actions for various models"""
    action = request.POST.get('action')
    model_type = request.POST.get('model_type')
    selected_ids = request.POST.getlist('selected_items')
    
    if not action or not model_type or not selected_ids:
        messages.error(request, 'Invalid bulk action request.')
        return redirect('admin_models')
    
    try:
        if model_type == 'user':
            users = User.objects.filter(id__in=selected_ids)
            if action == 'delete':
                count = users.count()
                users.delete()
                messages.success(request, f'Successfully deleted {count} users.')
            elif action == 'activate':
                users.update(is_active=True)
                messages.success(request, f'Successfully activated {users.count()} users.')
            elif action == 'deactivate':
                users.update(is_active=False)
                messages.success(request, f'Successfully deactivated {users.count()} users.')
        
        elif model_type == 'barter':
            barters = BarterOffer.objects.filter(id__in=selected_ids)
            if action == 'delete':
                count = barters.count()
                barters.delete()
                messages.success(request, f'Successfully deleted {count} barter offers.')
            elif action == 'close':
                barters.update(status='closed')
                messages.success(request, f'Successfully closed {barters.count()} barter offers.')
        
    except Exception as e:
        messages.error(request, f'Error performing bulk action: {str(e)}')
    
    return redirect('admin_models')

# Analytics and Reports
@login_required
@user_passes_test(is_admin)
def admin_analytics(request):
    """Admin analytics dashboard"""
    # User statistics
    user_stats = {
        'total_users': User.objects.count(),
        'students': User.objects.filter(role='student').count(),
        'experts': User.objects.filter(role='expert').count(),
        'admins': User.objects.filter(role='admin').count(),
    }
    
    # Course statistics
    course_stats = {
        'total_courses': Course.objects.count(),
        'active_courses': Course.objects.count(),
        'total_enrollments': CourseEnrollment.objects.count(),
    }
    
    # Barter statistics
    barter_stats = {
        'total_offers': BarterOffer.objects.count(),
        'open_offers': BarterOffer.objects.filter(status='open').count(),
        'matched_offers': BarterOffer.objects.filter(status='matched').count(),
        'closed_offers': BarterOffer.objects.filter(status='closed').count(),
    }
    
    context = {
        'user_stats': user_stats,
        'course_stats': course_stats,
        'barter_stats': barter_stats,
    }
    return render(request, 'admin/analytics.html', context)
