from django.core.management.base import BaseCommand
from core.models import Course, SkillCategory, UserProfile
from decimal import Decimal

class Command(BaseCommand):
    help = 'Populate database with Nepal-specific courses'

    def handle(self, *args, **options):
        self.stdout.write('Creating Nepal-specific courses...')
        
        # Create skill categories first
        categories = [
            ('Information Technology', 'Computer Science and IT related courses', 'laptop'),
            ('Management', 'Business and management courses', 'briefcase'),
            ('Hospitality', 'Hotel and tourism management', 'hotel'),
            ('Engineering', 'Engineering and technical courses', 'cogs'),
            ('Health Sciences', 'Medical and health related courses', 'heartbeat'),
            ('Arts & Humanities', 'Liberal arts and humanities', 'palette'),
        ]
        
        for name, desc, icon in categories:
            category, created = SkillCategory.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'icon': icon}
            )
            if created:
                self.stdout.write(f'Created category: {name}')

        # Nepal-specific courses
        courses_data = [
            # BIM Courses
            {
                'name': 'BIM - Bachelor in Information Management',
                'description': 'A comprehensive 4-year undergraduate program focusing on information systems, database management, and business applications. Designed for students interested in IT management and business analysis.',
                'duration': '4 years',
                'duration_hours': 3200,
                'fee': Decimal('450000.00'),  # NPR 4,50,000
                'category': 'Information Technology'
            },
            {
                'name': 'BIM - Database Management Systems',
                'description': 'Learn to design, implement, and manage databases using MySQL, Oracle, and PostgreSQL. Essential for BIM students and IT professionals.',
                'duration': '6 months',
                'duration_hours': 120,
                'fee': Decimal('25000.00'),
                'category': 'Information Technology'
            },
            {
                'name': 'BIM - System Analysis and Design',
                'description': 'Master the art of analyzing business requirements and designing efficient information systems. Core subject for BIM curriculum.',
                'duration': '4 months',
                'duration_hours': 80,
                'fee': Decimal('20000.00'),
                'category': 'Information Technology'
            },
            
            # BIT Courses
            {
                'name': 'BIT - Bachelor in Information Technology',
                'description': 'A 4-year technical program focusing on software development, networking, and emerging technologies. Perfect for aspiring software engineers and IT professionals.',
                'duration': '4 years',
                'duration_hours': 3200,
                'fee': Decimal('500000.00'),  # NPR 5,00,000
                'category': 'Information Technology'
            },
            {
                'name': 'BIT - Web Development with PHP & Laravel',
                'description': 'Build dynamic web applications using PHP and Laravel framework. Includes database integration and modern web development practices.',
                'duration': '3 months',
                'duration_hours': 60,
                'fee': Decimal('18000.00'),
                'category': 'Information Technology'
            },
            {
                'name': 'BIT - Mobile App Development (Android)',
                'description': 'Create Android applications using Java and Kotlin. Learn Android Studio, UI/UX design, and app deployment on Google Play Store.',
                'duration': '4 months',
                'duration_hours': 80,
                'fee': Decimal('22000.00'),
                'category': 'Information Technology'
            },
            
            # BHM Courses
            {
                'name': 'BHM - Bachelor in Hotel Management',
                'description': 'A comprehensive 4-year program covering hospitality operations, food & beverage management, and tourism. Ideal for careers in Nepal\'s growing tourism industry.',
                'duration': '4 years',
                'duration_hours': 3200,
                'fee': Decimal('400000.00'),  # NPR 4,00,000
                'category': 'Hospitality'
            },
            {
                'name': 'BHM - Food & Beverage Service',
                'description': 'Master the art of restaurant service, bar operations, and customer hospitality. Essential for hotel and restaurant management.',
                'duration': '2 months',
                'duration_hours': 40,
                'fee': Decimal('15000.00'),
                'category': 'Hospitality'
            },
            {
                'name': 'BHM - Tourism Management in Nepal',
                'description': 'Explore Nepal\'s tourism potential, trekking management, cultural tourism, and sustainable tourism practices.',
                'duration': '3 months',
                'duration_hours': 60,
                'fee': Decimal('20000.00'),
                'category': 'Hospitality'
            },
            
            # Additional Nepal-focused courses
            {
                'name': 'Digital Marketing for Nepali Businesses',
                'description': 'Learn digital marketing strategies tailored for the Nepali market. Includes social media marketing, SEO, and e-commerce.',
                'duration': '2 months',
                'duration_hours': 40,
                'fee': Decimal('12000.00'),
                'category': 'Management'
            },
            {
                'name': 'Nepali Language & Literature',
                'description': 'Comprehensive course on Nepali language, grammar, literature, and cultural context. Perfect for language enthusiasts.',
                'duration': '6 months',
                'duration_hours': 100,
                'fee': Decimal('8000.00'),
                'category': 'Arts & Humanities'
            },
            {
                'name': 'Entrepreneurship in Nepal',
                'description': 'Start your business in Nepal. Learn about business registration, taxation, market analysis, and funding opportunities.',
                'duration': '1 month',
                'duration_hours': 20,
                'fee': Decimal('10000.00'),
                'category': 'Management'
            },
            {
                'name': 'Python Programming for Beginners',
                'description': 'Learn Python programming from scratch. Perfect for BIM/BIT students and aspiring developers in Nepal.',
                'duration': '3 months',
                'duration_hours': 60,
                'fee': Decimal('15000.00'),
                'category': 'Information Technology'
            },
            {
                'name': 'Graphic Design with Photoshop & Illustrator',
                'description': 'Master graphic design tools popular in Nepal\'s creative industry. Build portfolio for freelancing or agency work.',
                'duration': '2 months',
                'duration_hours': 40,
                'fee': Decimal('12000.00'),
                'category': 'Arts & Humanities'
            },
            {
                'name': 'Accounting & Finance for Small Business',
                'description': 'Essential accounting skills for small businesses in Nepal. Learn VAT, taxation, and financial management.',
                'duration': '2 months',
                'duration_hours': 40,
                'fee': Decimal('14000.00'),
                'category': 'Management'
            },
            {
                'name': 'English Communication Skills',
                'description': 'Improve English speaking, writing, and presentation skills. Essential for career growth in Nepal.',
                'duration': '3 months',
                'duration_hours': 60,
                'fee': Decimal('8000.00'),
                'category': 'Arts & Humanities'
            },
        ]
        
        created_count = 0
        for course_data in courses_data:
            course, created = Course.objects.get_or_create(
                name=course_data['name'],
                defaults={
                    'description': course_data['description'],
                    'duration': course_data['duration'],
                    'duration_hours': course_data['duration_hours'],
                    'fee': course_data['fee'],
                }
            )
            if created:
                created_count += 1
                self.stdout.write(f'Created course: {course.name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} Nepal-specific courses!')
        )
