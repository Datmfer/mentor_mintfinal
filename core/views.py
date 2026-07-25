import os
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg, Count, Q
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import UserProfile, Course, CourseEnrollment, AwardedBadge, Certificate, MentoringSession, SessionBooking, Review, Message, Notification, BarterOffer, Conversation
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .decorators import role_required
from .forms import SignUpForm, LoginForm, MentoringSessionForm, ReviewForm, MessageForm, CourseForm, UserProfileForm, BarterOfferForm

def home(request):
    featured_courses = Course.objects.order_by('?')[:3]
    return render(request, 'home.html', {'featured_courses': featured_courses, 'user': request.user})

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.role == 'student':
                return redirect('student_dashboard')
            elif user.role == 'expert':
                return redirect('expert_dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

def user_login(request):
    # This view is overridden by auth_views.LoginView in urls.py, 
    # but we can add custom logic here if needed, for instance, after login signals.
    # For now, the redirection is handled by LOGIN_REDIRECT_URL and custom logic in templates.
    # Or, more cleanly, by creating a custom LoginView.
    # For simplicity, we will rely on the user's dashboard link in base.html after login.
    pass

def admin_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user and user.role == 'admin':
                login(request, user)
                return redirect('admin_dashboard')
    else:
        form = LoginForm()
    return render(request, 'registration/admin_login.html', {'form': form})

@login_required
@role_required(allowed_roles=['student'])
def student_dashboard(request):
    from django.utils import timezone
    from datetime import timedelta
    
    # Get user's enrollments with related data
    enrollments = CourseEnrollment.objects.filter(
        student=request.user
    ).select_related('course', 'certificate')
    
    # Get upcoming mentoring sessions (next 7 days)
    upcoming_sessions = SessionBooking.objects.filter(
        student=request.user,
        session__start_time__gte=timezone.now(),
        session__start_time__lte=timezone.now() + timedelta(days=7)
    ).select_related('session', 'session__expert').order_by('session__start_time')
    
    # Calculate total learning hours (assuming each course has a duration_hours field)
    total_learning_hours = sum(
        enrollment.course.duration_hours * (enrollment.completion_percentage / 100) 
        for enrollment in enrollments 
        if hasattr(enrollment.course, 'duration_hours')
    )
    
    # Get completed courses (assuming completion_percentage >= 90% means completed)
    completed_courses = len([e for e in enrollments if e.completion_percentage >= 90])
    
    # Get recommended courses (exclude already enrolled courses)
    enrolled_course_ids = enrollments.values_list('course_id', flat=True)
    recommended_courses = Course.objects.exclude(
        id__in=enrolled_course_ids
    ).annotate(
        avg_rating=Avg('reviews__rating'),
        review_count=Count('reviews')
    ).order_by('-avg_rating', '-review_count')[:4]
    
    # Get recent activity (enrollments, session bookings, etc.)
    recent_activity = []
    
    # Add enrollments to activity
    for enrollment in enrollments.order_by('-enrolled_at')[:5]:
        recent_activity.append({
            'type': 'enrollment',
            'title': f'Enrolled in {enrollment.course.name}',
            'timestamp': enrollment.enrolled_at,
            'icon': 'book',
            'color': 'text-blue-500',
            'bg_color': 'bg-blue-50',
            'link': f'/courses/{enrollment.course.id}/'
        })
    
    # Add completed courses to activity
    for enrollment in enrollments.filter(completion_percentage__gte=90).order_by('-enrolled_at')[:3]:
        recent_activity.append({
            'type': 'completion',
            'title': f'Completed {enrollment.course.name}',
            'timestamp': enrollment.enrolled_at,
            'icon': 'trophy',
            'color': 'text-yellow-500',
            'bg_color': 'bg-yellow-50',
            'link': f'/courses/{enrollment.course.id}/'
        })
    
    # Add upcoming sessions to activity
    for booking in upcoming_sessions[:3]:
        recent_activity.append({
            'type': 'session',
            'title': f'Upcoming session: {booking.session.topic}',
            'timestamp': booking.session.start_time,
            'icon': 'video',
            'color': 'text-green-500',
            'bg_color': 'bg-green-50',
            'link': f'/sessions/{booking.session.id}/'
        })
    
    # Sort all activity by timestamp
    recent_activity.sort(key=lambda x: x['timestamp'], reverse=True)
    
    # Learning goals (could be moved to a model in the future)
    learning_goals = [
        {
            'title': 'Complete Python Basics',
            'progress': 60,
            'target': 'Master Python fundamentals',
            'due_date': (timezone.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
            'color': 'blue'  # Added color field
        },
        {
            'title': 'Daily Learning Streak',
            'progress': 80,
            'target': '7 days in a row',
            'current': '5 days',
            'icon': 'fire',
            'color': 'yellow'  # Added color field
        }
    ]
    
    context = {
        'enrollments': enrollments,
        'upcoming_sessions': upcoming_sessions,
        'total_learning_hours': int(total_learning_hours),
        'completed_courses': completed_courses,
        'recommended_courses': recommended_courses,
        'recent_activity': recent_activity[:5],  # Show only 5 most recent
        'learning_goals': learning_goals,
    }
    
    return render(request, 'dashboards/student_dashboard.html', context)

@login_required
@role_required(allowed_roles=['expert'])
def expert_dashboard(request):
    mentoring_sessions = MentoringSession.objects.filter(expert=request.user).prefetch_related('bookings__student')
    context = {
        'mentoring_sessions': mentoring_sessions,
    }
    return render(request, 'dashboards/expert_dashboard.html', context)

@login_required
@role_required(allowed_roles=['admin'])
def admin_dashboard(request):
    return render(request, 'dashboards/admin_dashboard.html')

@login_required
@role_required(allowed_roles=['expert'])
def create_mentoring_session(request):
    if request.user.role != 'expert':
        return redirect('home') # Or some error page
    if request.method == 'POST':
        form = MentoringSessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.expert = request.user
            session.save()
            return redirect('expert_dashboard')
    else:
        form = MentoringSessionForm()
    return render(request, 'sessions/create_session.html', {'form': form})

@login_required
def mentoring_session_list(request):
    sessions = MentoringSession.objects.filter(is_available=True).select_related('expert')
    return render(request, 'sessions/session_list.html', {'sessions': sessions})

@login_required
@role_required(allowed_roles=['student'])
def book_session(request, session_id):
    session = MentoringSession.objects.get(id=session_id)
    if session.is_available:
        SessionBooking.objects.create(student=request.user, session=session)
        session.is_available = False
        session.save()
    return redirect('mentoring_session_list')

def course_list(request):
    courses = Course.objects.annotate(avg_rating=Avg('reviews__rating')).prefetch_related('reviews__student')
    return render(request, 'courses/course_list.html', {'courses': courses})

def course_detail(request, course_id):
    course = Course.objects.annotate(avg_rating=Avg('reviews__rating')).get(id=course_id)
    return render(request, 'courses/course_detail.html', {'course': course})

def mentor_index(request):
    # Get all experts with their related data
    mentors = UserProfile.objects.filter(role='expert')
    
    # Get distinct locations from mentors
    locations = sorted(set(mentor.location for mentor in mentors if mentor.location))
    
    # Get all available courses
    courses = Course.objects.all().order_by('name')
    
    # Apply filters
    course_filter = request.GET.get('course')
    location_filter = request.GET.get('location')
    search_query = request.GET.get('q')

    if course_filter:
        mentors = mentors.filter(courses_taught__id=course_filter)
    
    if location_filter:
        mentors = mentors.filter(location__icontains=location_filter)
        
    if search_query:
        mentors = mentors.filter(
            Q(username__icontains=search_query) |
            Q(skills__icontains=search_query) |
            Q(bio__icontains=search_query)
        )
    
    # Annotate with rating and review count
    mentors = mentors.annotate(
        avg_rating=Avg('reviews_received__rating'),
        review_count=Count('reviews_received')
    )

    context = {
        'mentors': mentors,
        'courses': courses,
        'locations': locations,
        'selected_course': int(course_filter) if course_filter else None,
        'selected_location': location_filter,
        'search_query': search_query or ''
    }
    return render(request, 'mentors/mentor_index.html', context)

def mentor_profile(request, mentor_id):
    mentor = get_object_or_404(UserProfile, id=mentor_id, role='expert')
    courses = Course.objects.filter(related_experts=mentor)
    sessions = MentoringSession.objects.filter(expert=mentor, is_available=True).order_by('start_time')
    
    # Calculate average rating from all reviews
    reviews = Review.objects.filter(expert=mentor)
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    
    context = {
        'mentor': mentor,
        'courses': courses,
        'sessions': sessions,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1) if avg_rating else None,
        'review_count': reviews.count(),
        'is_own_profile': request.user == mentor,
        'is_student': hasattr(request.user, 'role') and request.user.role == 'student',
    }
    return render(request, 'mentors/mentor_profile.html', context)

@login_required
@role_required(allowed_roles=['student'])
def add_review(request, course_id):
    course = Course.objects.get(id=course_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.student = request.user
            review.course = course
            review.save()
            return redirect('course_list')
    else:
        form = ReviewForm()
    return render(request, 'reviews/add_review.html', {'form': form, 'course': course})

@login_required
def inbox(request):
    # Get all conversations for the user
    conversations = Conversation.objects.filter(
        participants=request.user
    ).prefetch_related('participants', 'messages__sender')
    
    # Separate accepted conversations and pending requests
    accepted_conversations = conversations.filter(request_status='accepted')
    pending_requests = conversations.filter(
        request_status='pending'
    ).exclude(requester=request.user)
    
    # Calculate statistics
    total_conversations = accepted_conversations.count()
    unread_count = 0
    read_count = 0
    for conv in accepted_conversations:
        latest_msg = conv.get_latest_message()
        if latest_msg and not latest_msg.is_read and latest_msg.sender != request.user:
            unread_count += 1
        else:
            read_count += 1
    
    context = {
        'conversations': accepted_conversations,
        'pending_requests': pending_requests,
        'total_conversations': total_conversations,
        'unread_count': unread_count,
        'read_count': read_count,
        'pending_count': pending_requests.count(),
    }
    
    return render(request, 'messaging/inbox.html', context)

@login_required
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(
        Conversation, 
        id=conversation_id, 
        participants=request.user
    )
    
    # Check if conversation is accepted or if user is the requester
    if conversation.request_status == 'pending' and conversation.requester != request.user:
        messages.error(request, 'This conversation request is still pending.')
        return redirect('inbox')
    
    # Mark messages as read
    conversation.messages.filter(
        is_read=False
    ).exclude(sender=request.user).update(is_read=True)
    
    # Handle new message submission
    if request.method == 'POST':
        message_body = request.POST.get('message', '').strip()
        if message_body:
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                body=message_body
            )
            conversation.updated_at = timezone.now()
            conversation.save()
            return redirect('conversation_detail', conversation_id=conversation.id)
    
    messages_list = conversation.messages.all()
    other_participant = conversation.get_other_participant(request.user)
    
    context = {
        'conversation': conversation,
        'messages': messages_list,
        'other_participant': other_participant,
    }
    
    return render(request, 'messaging/conversation_detail.html', context)

@login_required
def start_conversation(request):
    if request.method == 'POST':
        recipient_username = request.POST.get('recipient', '').strip()
        message_body = request.POST.get('message', '').strip()
        
        if not recipient_username or not message_body:
            messages.error(request, 'Please provide both recipient and message.')
            return render(request, 'messaging/start_conversation.html')
        
        try:
            recipient = UserProfile.objects.get(username=recipient_username)
            
            if recipient == request.user:
                messages.error(request, 'You cannot send a message to yourself.')
                return render(request, 'messaging/start_conversation.html')
            
            # Check if conversation already exists
            existing_conversation = Conversation.objects.filter(
                participants=request.user
            ).filter(participants=recipient).first()
            
            if existing_conversation:
                # Add message to existing conversation
                Message.objects.create(
                    conversation=existing_conversation,
                    sender=request.user,
                    body=message_body
                )
                existing_conversation.updated_at = timezone.now()
                existing_conversation.save()
                return redirect('conversation_detail', conversation_id=existing_conversation.id)
            else:
                # Create new conversation
                conversation = Conversation.objects.create(
                    requester=request.user,
                    request_status='pending'
                )
                conversation.participants.add(request.user, recipient)
                
                # Create first message
                Message.objects.create(
                    conversation=conversation,
                    sender=request.user,
                    body=message_body
                )
                
                messages.success(request, f'Message request sent to {recipient.username}!')
                return redirect('inbox')
                
        except UserProfile.DoesNotExist:
            messages.error(request, 'User not found.')
    
    return render(request, 'messaging/start_conversation.html')

@login_required  
def accept_conversation_request(request, conversation_id):
    conversation = get_object_or_404(
        Conversation, 
        id=conversation_id, 
        participants=request.user,
        request_status='pending'
    )
    
    # Only the recipient can accept
    if conversation.requester == request.user:
        messages.error(request, 'You cannot accept your own message request.')
        return redirect('inbox')
    
    conversation.request_status = 'accepted'
    conversation.save()
    messages.success(request, 'Message request accepted!')
    return redirect('conversation_detail', conversation_id=conversation.id)

@login_required
def decline_conversation_request(request, conversation_id):
    conversation = get_object_or_404(
        Conversation, 
        id=conversation_id, 
        participants=request.user,
        request_status='pending'
    )
    
    # Only the recipient can decline
    if conversation.requester == request.user:
        messages.error(request, 'You cannot decline your own message request.')
        return redirect('inbox')
    
    conversation.request_status = 'declined'
    conversation.save()
    messages.success(request, 'Message request declined.')
    return redirect('inbox')

@login_required
def send_message(request):
    if request.method == 'POST':
        # Legacy support - redirect to start_conversation
        return start_conversation(request)
            
        form = MessageForm(post_data)
        
        if form.is_valid():
            try:
                message = form.save(commit=False)
                message.sender = request.user
                message.save()
                
                # Create notification for the recipient
                Notification.objects.create(
                    recipient=message.recipient, 
                    message=f"You have a new message from {request.user.username}"
                )
                
                # Return success response for AJAX
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    from django.http import JsonResponse
                    return JsonResponse({
                        'status': 'success',
                        'message': 'Message sent successfully!'
                    })
                return redirect('inbox')
                
            except Exception as e:
                # Handle any unexpected errors
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    from django.http import JsonResponse
                    return JsonResponse({
                        'status': 'error',
                        'message': str(e)
                    }, status=500)
                raise
        else:
            # Handle form validation errors
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                # Convert form errors to a more readable format
                errors = {}
                for field, error_list in form.errors.items():
                    errors[field] = [str(error) for error in error_list]
                return JsonResponse({
                    'status': 'error',
                    'errors': errors
                }, status=400)
    
    # If not POST or form is invalid for non-AJAX request
    form = MessageForm()
    return render(request, 'messaging/send_message.html', {'form': form})

@login_required
def notifications(request):
    notifications = Notification.objects.filter(recipient=request.user, is_read=False).order_by('-created_at')
    return render(request, 'notifications/notifications.html', {'notifications': notifications})

def barter_list(request):
    offers = BarterOffer.objects.filter(status='open').select_related('student').order_by('-id')
    return render(request, 'barter/barter_list.html', {'offers': offers})

@login_required
def edit_barter(request, barter_id):
    barter_offer = get_object_or_404(BarterOffer, id=barter_id, student=request.user)
    if request.method == 'POST':
        form = BarterOfferForm(request.POST, instance=barter_offer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Barter offer has been updated successfully.')
            return redirect('barter_list')
    else:
        form = BarterOfferForm(instance=barter_offer)
    return render(request, 'barter/barter_form.html', {'form': form, 'title': 'Edit Barter Offer'})

@login_required
def close_barter(request, barter_id):
    barter_offer = get_object_or_404(BarterOffer, id=barter_id, student=request.user)
    if request.method == 'POST':
        barter_offer.status = 'closed'
        barter_offer.save()
        messages.success(request, 'Barter offer has been closed successfully.')
    return redirect('barter_list')

@login_required
def barter_create(request):
    if request.method == 'POST':
        form = BarterOfferForm(request.POST)
        if form.is_valid():
            barter_offer = form.save(commit=False)
            barter_offer.student = request.user
            barter_offer.save()
            messages.success(request, 'Your barter offer has been created successfully!')
            return redirect('barter_list')
    else:
        form = BarterOfferForm()
    return render(request, 'barter/barter_form.html', {'form': form, 'title': 'Create Barter Offer'})

@login_required
def book_barter(request, barter_id):
    barter_offer = get_object_or_404(BarterOffer, id=barter_id, status='open')
    if request.user == barter_offer.student:
        messages.warning(request, 'You cannot book your own barter offer.')
        return redirect('barter_list')
    
    if request.method == 'POST':
        # Create a message to the barter offer creator
        message = Message(
            sender=request.user,
            recipient=barter_offer.student,
            subject=f'Interest in Barter: {barter_offer.offered_skill} for {barter_offer.requested_skill}',
            body=f"""Hello {barter_offer.student.username},

I'm interested in your barter offer: "{barter_offer.offered_skill}" in exchange for "{barter_offer.requested_skill}".

Here's a bit about what I can offer: [Your message here]

Looking forward to your response!

Best regards,
{request.user.username}"""
        )
        message.save()
        
        # Optionally mark the barter as matched if you want to close it after first response
        # barter_offer.status = 'matched'
        # barter_offer.save()
        
        messages.success(request, 'Your interest has been sent to the offer creator. Check your messages for their response.')
        return redirect('barter_list')
    
    return render(request, 'barter/barter_confirm_book.html', {'barter_offer': barter_offer})

@login_required
@role_required(allowed_roles=['expert'])
def manage_courses(request):
    courses = Course.objects.filter(related_experts=request.user)
    return render(request, 'courses/manage_courses.html', {'courses': courses})

@login_required
@role_required(allowed_roles=['expert'])
def create_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.save()
            course.related_experts.add(request.user)
            return redirect('manage_courses')
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Create Course'})

@login_required
@role_required(allowed_roles=['expert'])
def update_course(request, course_id):
    course = get_object_or_404(Course, id=course_id, related_experts=request.user)
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            return redirect('manage_courses')
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Update Course'})

@login_required
@role_required(allowed_roles=['expert'])
def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id, related_experts=request.user)
    if request.method == 'POST':
        course.delete()
        return redirect('manage_courses')
    return render(request, 'courses/confirm_delete.html', {'object': course})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserProfileForm(
            request.POST, 
            request.FILES, 
            instance=request.user
        )
        if form.is_valid():
            user = form.save(commit=False)
            
            # Handle profile picture upload
            if 'profile_picture' in request.FILES:
                # Delete old profile picture if it exists
                if user.profile_picture and os.path.isfile(user.profile_picture.path):
                    os.remove(user.profile_picture.path)
                user.profile_picture = request.FILES['profile_picture']
            
            user.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'profile/edit_profile.html', {
        'form': form,
        'title': 'Edit Profile',
        'current_tab': 'profile'
    })

@login_required
@require_POST
def mark_message_read(request, message_id):
    """Mark a single message as read"""
    try:
        message = get_object_or_404(Message, id=message_id, recipient=request.user)
        message.is_read = True
        message.save()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
@require_POST
def mark_all_messages_read(request):
    """Mark all messages as read for the current user"""
    try:
        Message.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
@require_POST
def delete_message(request, message_id):
    """Delete a message"""
    try:
        message = get_object_or_404(Message, id=message_id, recipient=request.user)
        message.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
