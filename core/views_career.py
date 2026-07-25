from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from core.models import Course, UserProfile, SkillCategory
import json

@login_required
def career_guidance(request):
    """Main career guidance page"""
    return render(request, 'career/career_guidance.html')

@csrf_exempt
@login_required
def get_career_recommendations(request):
    """API endpoint for getting AI career recommendations"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            interests = data.get('interests', '').lower()
            experience = data.get('experience', '').lower()
            goals = data.get('goals', '').lower()
            
            recommendations = generate_career_recommendations(interests, experience, goals)
            
            return JsonResponse({
                'success': True,
                'recommendations': recommendations
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def generate_career_recommendations(interests, experience, goals):
    """Generate career recommendations based on user input"""
    recommendations = {
        'courses': [],
        'mentors': [],
        'career_paths': [],
        'next_steps': []
    }
    
    # Course recommendations based on interests
    if any(keyword in interests for keyword in ['programming', 'coding', 'software', 'development', 'computer']):
        courses = Course.objects.filter(
            name__icontains='BIT'
        ) | Course.objects.filter(
            name__icontains='Python'
        ) | Course.objects.filter(
            name__icontains='Web Development'
        )
        recommendations['courses'] = [
            {
                'name': course.name,
                'description': course.description[:150] + '...',
                'duration': course.duration,
                'fee': str(course.fee),
                'url': f'/courses/{course.id}/'
            } for course in courses[:3]
        ]
        recommendations['career_paths'] = [
            'Software Developer',
            'Web Developer',
            'Mobile App Developer',
            'System Analyst',
            'IT Consultant'
        ]
    
    elif any(keyword in interests for keyword in ['business', 'management', 'entrepreneur', 'startup']):
        courses = Course.objects.filter(
            name__icontains='BIM'
        ) | Course.objects.filter(
            name__icontains='Management'
        ) | Course.objects.filter(
            name__icontains='Entrepreneur'
        )
        recommendations['courses'] = [
            {
                'name': course.name,
                'description': course.description[:150] + '...',
                'duration': course.duration,
                'fee': str(course.fee),
                'url': f'/courses/{course.id}/'
            } for course in courses[:3]
        ]
        recommendations['career_paths'] = [
            'Business Analyst',
            'Project Manager',
            'Entrepreneur',
            'Business Consultant',
            'Operations Manager'
        ]
    
    elif any(keyword in interests for keyword in ['hotel', 'tourism', 'hospitality', 'travel']):
        courses = Course.objects.filter(
            name__icontains='BHM'
        ) | Course.objects.filter(
            name__icontains='Tourism'
        ) | Course.objects.filter(
            name__icontains='Hotel'
        )
        recommendations['courses'] = [
            {
                'name': course.name,
                'description': course.description[:150] + '...',
                'duration': course.duration,
                'fee': str(course.fee),
                'url': f'/courses/{course.id}/'
            } for course in courses[:3]
        ]
        recommendations['career_paths'] = [
            'Hotel Manager',
            'Tourism Guide',
            'Event Manager',
            'Restaurant Manager',
            'Travel Consultant'
        ]
    
    elif any(keyword in interests for keyword in ['marketing', 'digital', 'social media', 'advertising']):
        courses = Course.objects.filter(
            name__icontains='Digital Marketing'
        ) | Course.objects.filter(
            name__icontains='Graphic Design'
        )
        recommendations['courses'] = [
            {
                'name': course.name,
                'description': course.description[:150] + '...',
                'duration': course.duration,
                'fee': str(course.fee),
                'url': f'/courses/{course.id}/'
            } for course in courses[:3]
        ]
        recommendations['career_paths'] = [
            'Digital Marketing Specialist',
            'Social Media Manager',
            'Content Creator',
            'SEO Specialist',
            'Brand Manager'
        ]
    
    # Mentor recommendations
    mentors = UserProfile.objects.filter(role='expert', is_verified=True)[:3]
    recommendations['mentors'] = [
        {
            'name': mentor.get_full_name(),
            'expertise': mentor.expertise,
            'location': mentor.location,
            'rating': mentor.rating,
            'individual_fee': str(mentor.individual_fee),
            'url': f'/mentors/{mentor.id}/'
        } for mentor in mentors
    ]
    
    # Next steps based on experience level
    if 'beginner' in experience or 'new' in experience:
        recommendations['next_steps'] = [
            'Start with foundational courses in your area of interest',
            'Connect with a mentor for guidance',
            'Join study groups or online communities',
            'Practice with small projects',
            'Build a portfolio of your work'
        ]
    elif 'intermediate' in experience:
        recommendations['next_steps'] = [
            'Take advanced courses to deepen your skills',
            'Work on real-world projects',
            'Network with professionals in your field',
            'Consider specialization in a niche area',
            'Start freelancing or internships'
        ]
    else:  # Advanced
        recommendations['next_steps'] = [
            'Become a mentor to help others',
            'Start your own business or consultancy',
            'Contribute to open-source projects',
            'Speak at conferences or events',
            'Develop leadership skills'
        ]
    
    return recommendations

@login_required
def career_assessment(request):
    """Career assessment questionnaire"""
    if request.method == 'POST':
        # Process assessment results
        assessment_data = {
            'technical_skills': request.POST.get('technical_skills'),
            'soft_skills': request.POST.get('soft_skills'),
            'interests': request.POST.get('interests'),
            'work_style': request.POST.get('work_style'),
            'goals': request.POST.get('goals')
        }
        
        # Generate personalized recommendations
        recommendations = process_assessment(assessment_data)
        
        return render(request, 'career/assessment_results.html', {
            'recommendations': recommendations,
            'assessment_data': assessment_data
        })
    
    return render(request, 'career/career_assessment.html')

def process_assessment(assessment_data):
    """Process career assessment and generate recommendations"""
    recommendations = {
        'primary_path': '',
        'courses': [],
        'mentors': [],
        'skills_to_develop': [],
        'timeline': ''
    }
    
    technical = assessment_data.get('technical_skills', '').lower()
    interests = assessment_data.get('interests', '').lower()
    
    # Determine primary career path
    if 'programming' in technical or 'coding' in interests:
        recommendations['primary_path'] = 'Software Development'
        recommendations['skills_to_develop'] = [
            'Advanced Programming Languages',
            'Database Management',
            'Version Control (Git)',
            'Problem Solving',
            'System Design'
        ]
        recommendations['timeline'] = '6-12 months for job readiness'
    elif 'business' in interests or 'management' in technical:
        recommendations['primary_path'] = 'Business Management'
        recommendations['skills_to_develop'] = [
            'Leadership',
            'Project Management',
            'Financial Analysis',
            'Strategic Planning',
            'Communication'
        ]
        recommendations['timeline'] = '3-6 months for entry-level positions'
    elif 'design' in technical or 'creative' in interests:
        recommendations['primary_path'] = 'Creative Design'
        recommendations['skills_to_develop'] = [
            'Adobe Creative Suite',
            'UI/UX Design',
            'Brand Development',
            'Typography',
            'Color Theory'
        ]
        recommendations['timeline'] = '4-8 months to build portfolio'
    
    # Get relevant courses and mentors
    courses = Course.objects.all()[:3]
    mentors = UserProfile.objects.filter(role='expert')[:3]
    
    recommendations['courses'] = courses
    recommendations['mentors'] = mentors
    
    return recommendations
