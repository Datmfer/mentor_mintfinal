from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from core.models import UserProfile, SkillCategory
from decimal import Decimal
import random

class Command(BaseCommand):
    help = 'Populate database with Nepal-focused mentor profiles'

    def handle(self, *args, **options):
        self.stdout.write('Creating Nepal-focused mentor profiles...')
        
        # Nepal-focused mentor data
        mentors_data = [
            {
                'username': 'rajesh_bim_expert',
                'email': 'rajesh.sharma@mentormint.com',
                'first_name': 'Rajesh',
                'last_name': 'Sharma',
                'bio': 'BIM graduate from Tribhuvan University with 8+ years in IT management. Specialized in database systems and business analysis. Currently working as IT Manager at a leading Nepali bank.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'BIM, Database Management, System Analysis, Business Intelligence',
                'individual_fee': Decimal('2000.00'),
                'group_fee': Decimal('1200.00'),
                'skills': ['Information Technology']
            },
            {
                'username': 'priya_bit_developer',
                'email': 'priya.thapa@mentormint.com',
                'first_name': 'Priya',
                'last_name': 'Thapa',
                'bio': 'Senior Software Developer with BIT background. Expert in web development, mobile apps, and modern frameworks. Freelancer helping Nepali startups build digital solutions.',
                'location': 'Pokhara, Nepal',
                'expertise': 'BIT, Web Development, Mobile Apps, Laravel, React',
                'individual_fee': Decimal('2500.00'),
                'group_fee': Decimal('1500.00'),
                'skills': ['Information Technology']
            },
            {
                'username': 'amit_bhm_manager',
                'email': 'amit.gurung@mentormint.com',
                'first_name': 'Amit',
                'last_name': 'Gurung',
                'bio': 'BHM graduate and Hotel Manager with 10+ years in Nepal\'s hospitality industry. Managed luxury hotels in Kathmandu and Everest region. Expert in tourism and hospitality operations.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'BHM, Hotel Management, Tourism, Food & Beverage, Customer Service',
                'individual_fee': Decimal('1800.00'),
                'group_fee': Decimal('1000.00'),
                'skills': ['Hospitality']
            },
            {
                'username': 'sita_digital_marketer',
                'email': 'sita.rai@mentormint.com',
                'first_name': 'Sita',
                'last_name': 'Rai',
                'bio': 'Digital Marketing expert helping Nepali businesses grow online. Specialized in social media marketing, SEO, and e-commerce. Worked with 100+ local businesses.',
                'location': 'Lalitpur, Nepal',
                'expertise': 'Digital Marketing, SEO, Social Media, E-commerce, Content Marketing',
                'individual_fee': Decimal('1500.00'),
                'group_fee': Decimal('800.00'),
                'skills': ['Management']
            },
            {
                'username': 'krishna_entrepreneur',
                'email': 'krishna.nepal@mentormint.com',
                'first_name': 'Krishna',
                'last_name': 'Nepal',
                'bio': 'Successful entrepreneur and business consultant. Founded 3 startups in Nepal. Expert in business planning, funding, and market analysis for Nepali market.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'Entrepreneurship, Business Planning, Startup Funding, Market Analysis',
                'individual_fee': Decimal('3000.00'),
                'group_fee': Decimal('2000.00'),
                'skills': ['Management']
            },
            {
                'username': 'maya_python_teacher',
                'email': 'maya.shrestha@mentormint.com',
                'first_name': 'Maya',
                'last_name': 'Shrestha',
                'bio': 'Computer Science lecturer and Python expert. Teaching programming for 6+ years at various colleges in Nepal. Passionate about making coding accessible to Nepali students.',
                'location': 'Bhaktapur, Nepal',
                'expertise': 'Python Programming, Data Science, Machine Learning, Teaching',
                'individual_fee': Decimal('1800.00'),
                'group_fee': Decimal('1000.00'),
                'skills': ['Information Technology']
            },
            {
                'username': 'ramesh_graphic_designer',
                'email': 'ramesh.tamang@mentormint.com',
                'first_name': 'Ramesh',
                'last_name': 'Tamang',
                'bio': 'Creative graphic designer with 7+ years experience. Worked with major Nepali brands and advertising agencies. Expert in Adobe Creative Suite and brand design.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'Graphic Design, Branding, Adobe Photoshop, Illustrator, UI/UX',
                'individual_fee': Decimal('1600.00'),
                'group_fee': Decimal('900.00'),
                'skills': ['Arts & Humanities']
            },
            {
                'username': 'sunita_accountant',
                'email': 'sunita.kc@mentormint.com',
                'first_name': 'Sunita',
                'last_name': 'KC',
                'bio': 'Chartered Accountant with expertise in Nepali taxation and business accounting. Helps small businesses with VAT, income tax, and financial management.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'Accounting, Taxation, VAT, Financial Management, Auditing',
                'individual_fee': Decimal('2200.00'),
                'group_fee': Decimal('1300.00'),
                'skills': ['Management']
            },
            {
                'username': 'binod_english_teacher',
                'email': 'binod.adhikari@mentormint.com',
                'first_name': 'Binod',
                'last_name': 'Adhikari',
                'bio': 'English language instructor with MA in English Literature. 10+ years teaching experience. Helps students improve communication skills for career advancement.',
                'location': 'Pokhara, Nepal',
                'expertise': 'English Communication, IELTS Preparation, Business English, Writing Skills',
                'individual_fee': Decimal('1200.00'),
                'group_fee': Decimal('600.00'),
                'skills': ['Arts & Humanities']
            },
            {
                'username': 'deepak_tourism_guide',
                'email': 'deepak.lama@mentormint.com',
                'first_name': 'Deepak',
                'last_name': 'Lama',
                'bio': 'Licensed tourism guide and trekking expert. 12+ years experience in Nepal\'s tourism industry. Expert in Everest, Annapurna, and cultural tours.',
                'location': 'Namche Bazaar, Nepal',
                'expertise': 'Tourism Guiding, Trekking, Cultural Tours, Adventure Tourism, Safety',
                'individual_fee': Decimal('1500.00'),
                'group_fee': Decimal('800.00'),
                'skills': ['Hospitality']
            },
            {
                'username': 'anita_data_analyst',
                'email': 'anita.poudel@mentormint.com',
                'first_name': 'Anita',
                'last_name': 'Poudel',
                'bio': 'Data Analyst with BIM background. Expert in Excel, SQL, and data visualization. Helps businesses make data-driven decisions using modern analytics tools.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'Data Analysis, Excel, SQL, Power BI, Business Intelligence, Statistics',
                'individual_fee': Decimal('2000.00'),
                'group_fee': Decimal('1200.00'),
                'skills': ['Information Technology']
            },
            {
                'username': 'suresh_network_admin',
                'email': 'suresh.magar@mentormint.com',
                'first_name': 'Suresh',
                'last_name': 'Magar',
                'bio': 'Network Administrator and IT support specialist. BIT graduate with CCNA certification. Manages IT infrastructure for multiple companies in Nepal.',
                'location': 'Kathmandu, Nepal',
                'expertise': 'Network Administration, IT Support, CCNA, Server Management, Cybersecurity',
                'individual_fee': Decimal('1800.00'),
                'group_fee': Decimal('1000.00'),
                'skills': ['Information Technology']
            }
        ]
        
        created_count = 0
        for mentor_data in mentors_data:
            # Check if user already exists
            if not UserProfile.objects.filter(username=mentor_data['username']).exists():
                # Create mentor profile
                mentor = UserProfile.objects.create(
                    username=mentor_data['username'],
                    email=mentor_data['email'],
                    first_name=mentor_data['first_name'],
                    last_name=mentor_data['last_name'],
                    password=make_password('mentormint123'),  # Default password
                    role='expert',
                    bio=mentor_data['bio'],
                    location=mentor_data['location'],
                    expertise=mentor_data['expertise'],
                    individual_fee=mentor_data['individual_fee'],
                    group_fee=mentor_data['group_fee'],
                    is_verified=True,
                    rating=round(random.uniform(4.2, 5.0), 1)  # Random high rating
                )
                
                # Add skills to mentor
                for skill_name in mentor_data['skills']:
                    try:
                        skill = SkillCategory.objects.get(name=skill_name)
                        mentor.skills.add(skill)
                    except SkillCategory.DoesNotExist:
                        self.stdout.write(f'Skill category "{skill_name}" not found')
                
                created_count += 1
                self.stdout.write(f'Created mentor: {mentor.get_full_name()}')
            else:
                self.stdout.write(f'Mentor {mentor_data["username"]} already exists')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} Nepal-focused mentors!')
        )
        
        if created_count > 0:
            self.stdout.write(
                self.style.WARNING('Default password for all mentors is: mentormint123')
            )
