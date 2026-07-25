from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Q
from core.models import UserProfile, Course, CourseEnrollment, Certificate, Badge, Review, BarterOffer
from datetime import datetime, timedelta
from django.utils import timezone

@login_required
def enhanced_profile(request, user_id=None):
    """Enhanced profile view with detailed progress tracking"""
    if user_id:
        profile = get_object_or_404(UserProfile, id=user_id)
    else:
        profile = request.user
    
    # Basic profile stats
    enrollments = CourseEnrollment.objects.filter(student=profile)
    certificates = Certificate.objects.filter(student=profile)
    badges = Badge.objects.filter(user=profile)
    
    # Progress calculations
    total_courses = enrollments.count()
    completed_courses = enrollments.filter(completed=True).count()
    in_progress_courses = enrollments.filter(completed=False).count()
    
    completion_rate = (completed_courses / total_courses * 100) if total_courses > 0 else 0
    
    # Learning hours calculation
    total_hours = sum([enrollment.course.duration_hours for enrollment in enrollments])
    completed_hours = sum([enrollment.course.duration_hours for enrollment in enrollments.filter(completed=True)])
    
    # Recent activity (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_enrollments = enrollments.filter(enrollment_date__gte=thirty_days_ago).count()
    recent_completions = enrollments.filter(completed=True, completion_date__gte=thirty_days_ago).count()
    
    # Skill categories progress
    skill_progress = {}
    for enrollment in enrollments:
        course = enrollment.course
        # Get course category (assuming we have a way to categorize courses)
        category = "General"  # Default category
        if "BIM" in course.name:
            category = "Information Management"
        elif "BIT" in course.name:
            category = "Information Technology"
        elif "BHM" in course.name:
            category = "Hotel Management"
        elif "Programming" in course.name or "Python" in course.name:
            category = "Programming"
        elif "Marketing" in course.name:
            category = "Marketing"
        elif "Design" in course.name:
            category = "Design"
        
        if category not in skill_progress:
            skill_progress[category] = {'total': 0, 'completed': 0}
        
        skill_progress[category]['total'] += 1
        if enrollment.completed:
            skill_progress[category]['completed'] += 1
    
    # Calculate completion percentage for each skill category
    for category in skill_progress:
        total = skill_progress[category]['total']
        completed = skill_progress[category]['completed']
        skill_progress[category]['percentage'] = (completed / total * 100) if total > 0 else 0
    
    # Learning streak calculation
    learning_streak = calculate_learning_streak(profile)
    
    # Achievements and milestones
    achievements = []
    if completed_courses >= 1:
        achievements.append({'title': 'First Course Completed', 'icon': 'fas fa-trophy', 'color': 'text-yellow-500'})
    if completed_courses >= 5:
        achievements.append({'title': 'Learning Enthusiast', 'icon': 'fas fa-star', 'color': 'text-blue-500'})
    if completed_courses >= 10:
        achievements.append({'title': 'Knowledge Seeker', 'icon': 'fas fa-medal', 'color': 'text-purple-500'})
    if learning_streak >= 7:
        achievements.append({'title': '7-Day Learning Streak', 'icon': 'fas fa-fire', 'color': 'text-red-500'})
    if certificates.count() >= 3:
        achievements.append({'title': 'Certified Professional', 'icon': 'fas fa-certificate', 'color': 'text-green-500'})
    
    # Barter activity (if user is involved in bartering)
    barter_offers = BarterOffer.objects.filter(Q(offerer=profile) | Q(requester=profile))
    successful_barters = barter_offers.filter(status='completed').count()
    
    # Reviews and ratings (if user is an expert)
    if profile.role == 'expert':
        reviews = Review.objects.filter(expert=profile)
        avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
        total_reviews = reviews.count()
    else:
        avg_rating = 0
        total_reviews = 0
    
    context = {
        'profile': profile,
        'is_own_profile': profile == request.user,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'in_progress_courses': in_progress_courses,
        'completion_rate': round(completion_rate, 1),
        'total_hours': total_hours,
        'completed_hours': completed_hours,
        'certificates_count': certificates.count(),
        'badges_count': badges.count(),
        'recent_enrollments': recent_enrollments,
        'recent_completions': recent_completions,
        'skill_progress': skill_progress,
        'learning_streak': learning_streak,
        'achievements': achievements,
        'successful_barters': successful_barters,
        'avg_rating': round(avg_rating, 1),
        'total_reviews': total_reviews,
        'enrollments': enrollments.order_by('-enrollment_date')[:5],
        'certificates': certificates.order_by('-issue_date')[:3],
        'badges': badges.order_by('-earned_date')[:6],
    }
    
    return render(request, 'profile/enhanced_profile.html', context)

def calculate_learning_streak(user):
    """Calculate the current learning streak for a user"""
    enrollments = CourseEnrollment.objects.filter(student=user).order_by('-enrollment_date')
    
    if not enrollments:
        return 0
    
    streak = 0
    current_date = timezone.now().date()
    
    # Check each day going backwards
    for i in range(30):  # Check last 30 days
        check_date = current_date - timedelta(days=i)
        
        # Check if user had any learning activity on this date
        daily_activity = enrollments.filter(enrollment_date__date=check_date).exists()
        
        if daily_activity:
            streak += 1
        else:
            break  # Streak is broken
    
    return streak

@login_required
def learning_analytics(request):
    """Detailed learning analytics page"""
    profile = request.user
    
    # Monthly progress data for charts
    monthly_data = []
    for i in range(12):
        month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)
        
        enrollments = CourseEnrollment.objects.filter(
            student=profile,
            enrollment_date__range=[month_start, month_end]
        ).count()
        
        completions = CourseEnrollment.objects.filter(
            student=profile,
            completed=True,
            completion_date__range=[month_start, month_end]
        ).count()
        
        monthly_data.append({
            'month': month_start.strftime('%b %Y'),
            'enrollments': enrollments,
            'completions': completions
        })
    
    monthly_data.reverse()  # Show oldest to newest
    
    # Learning time distribution
    time_distribution = {}
    enrollments = CourseEnrollment.objects.filter(student=profile)
    
    for enrollment in enrollments:
        hour = enrollment.enrollment_date.hour
        time_period = "Morning" if 6 <= hour < 12 else "Afternoon" if 12 <= hour < 18 else "Evening" if 18 <= hour < 22 else "Night"
        time_distribution[time_period] = time_distribution.get(time_period, 0) + 1
    
    context = {
        'monthly_data': monthly_data,
        'time_distribution': time_distribution,
    }
    
    return render(request, 'profile/learning_analytics.html', context)
