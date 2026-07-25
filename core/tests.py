from django.test import TestCase, Client
from django.urls import reverse
from core.models import UserProfile, MentoringSession, SessionBooking, Course, Review, Message, Notification
from django.utils import timezone
import datetime

class UserAuthenticationTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_user = UserProfile.objects.create_user(username='student', password='password', role='student')
        self.expert_user = UserProfile.objects.create_user(username='expert', password='password', role='expert')
        self.admin_user = UserProfile.objects.create_user(username='admin', password='password', role='admin', is_staff=True)

    def test_student_login(self):
        response = self.client.post(reverse('login'), {'username': 'student', 'password': 'password'})
        self.assertEqual(response.status_code, 302) # Redirects on successful login
        self.assertIn('_auth_user_id', self.client.session)

    def test_expert_login(self):
        response = self.client.post(reverse('login'), {'username': 'expert', 'password': 'password'})
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_admin_login(self):
        response = self.client.post(reverse('admin_login'), {'username': 'admin', 'password': 'password'})
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_invalid_login(self):
        response = self.client.post(reverse('login'), {'username': 'student', 'password': 'wrongpassword'})
        self.assertEqual(response.status_code, 200) # Stays on the login page
        self.assertNotIn('_auth_user_id', self.client.session)

class DashboardAccessTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_user = UserProfile.objects.create_user(username='student', password='password', role='student')
        self.expert_user = UserProfile.objects.create_user(username='expert', password='password', role='expert')
        self.admin_user = UserProfile.objects.create_user(username='admin', password='password', role='admin', is_staff=True)

    def test_student_dashboard_access(self):
        self.client.login(username='student', password='password')
        response = self.client.get(reverse('student_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_student_dashboard_access_denied_for_expert(self):
        self.client.login(username='expert', password='password')
        response = self.client.get(reverse('student_dashboard'))
        self.assertEqual(response.status_code, 403) # Permission Denied

    def test_expert_dashboard_access(self):
        self.client.login(username='expert', password='password')
        response = self.client.get(reverse('expert_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_expert_dashboard_access_denied_for_student(self):
        self.client.login(username='student', password='password')
        response = self.client.get(reverse('expert_dashboard'))
        self.assertEqual(response.status_code, 403)

    def test_admin_dashboard_access(self):
        self.client.login(username='admin', password='password')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_admin_dashboard_access_denied_for_student(self):
        self.client.login(username='student', password='password')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 403)

class MentoringSessionTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_user = UserProfile.objects.create_user(username='student', password='password', role='student')
        self.expert_user = UserProfile.objects.create_user(username='expert', password='password', role='expert')
        self.session = MentoringSession.objects.create(
            expert=self.expert_user,
            topic='Test Session',
            description='A session for testing',
            start_time=timezone.now() + datetime.timedelta(days=1),
            end_time=timezone.now() + datetime.timedelta(days=1, hours=1)
        )

    def test_create_session_as_expert(self):
        self.client.login(username='expert', password='password')
        response = self.client.post(reverse('create_mentoring_session'), {
            'topic': 'New Session',
            'description': 'Another test session',
            'start_time': timezone.now() + datetime.timedelta(days=2),
            'end_time': timezone.now() + datetime.timedelta(days=2, hours=1)
        })
        self.assertEqual(response.status_code, 302) # Redirects on success
        self.assertTrue(MentoringSession.objects.filter(topic='New Session').exists())

    def test_create_session_denied_for_student(self):
        self.client.login(username='student', password='password')
        response = self.client.get(reverse('create_mentoring_session'))
        self.assertEqual(response.status_code, 403)

    def test_book_session_as_student(self):
        self.client.login(username='student', password='password')
        response = self.client.post(reverse('book_session', args=[self.session.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SessionBooking.objects.filter(student=self.student_user, session=self.session).exists())
        self.session.refresh_from_db()
        self.assertFalse(self.session.is_available)

    def test_book_session_denied_for_expert(self):
        self.client.login(username='expert', password='password')
        response = self.client.get(reverse('book_session', args=[self.session.id]))
        self.assertEqual(response.status_code, 403)

    def test_session_list_view(self):
        self.client.login(username='student', password='password')
        response = self.client.get(reverse('mentoring_session_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Session')

class ReviewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_user = UserProfile.objects.create_user(username='student', password='password', role='student')
        self.expert_user = UserProfile.objects.create_user(username='expert', password='password', role='expert')
        self.course = Course.objects.create(name='Test Course', description='A course for testing reviews')

    def test_add_review_as_student(self):
        self.client.login(username='student', password='password')
        response = self.client.post(reverse('add_review', args=[self.course.id]), {
            'rating': 5,
            'comment': 'Great course!'
        })
        self.assertEqual(response.status_code, 302) # Redirects on success
        self.assertTrue(Review.objects.filter(course=self.course, student=self.student_user).exists())

    def test_add_review_denied_for_expert(self):
        self.client.login(username='expert', password='password')
        response = self.client.get(reverse('add_review', args=[self.course.id]))
        self.assertEqual(response.status_code, 403)

    def test_average_rating_display(self):
        Review.objects.create(course=self.course, student=self.student_user, rating=4, comment='Good')
        another_student = UserProfile.objects.create_user(username='student2', password='password', role='student')
        Review.objects.create(course=self.course, student=another_student, rating=5, comment='Excellent')
        
        response = self.client.get(reverse('course_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Average Rating: 4.5')

class MessagingTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = UserProfile.objects.create_user(username='user1', password='password', role='student')
        self.user2 = UserProfile.objects.create_user(username='user2', password='password', role='expert')

    def test_send_message(self):
        self.client.login(username='user1', password='password')
        response = self.client.post(reverse('send_message'), {
            'recipient': self.user2.id,
            'subject': 'Test Message',
            'body': 'This is a test.'
        })
        self.assertEqual(response.status_code, 302) # Redirects to inbox
        self.assertTrue(Message.objects.filter(sender=self.user1, recipient=self.user2).exists())

    def test_inbox_view(self):
        Message.objects.create(sender=self.user1, recipient=self.user2, subject='Hi', body='Hello')
        self.client.login(username='user2', password='password')
        response = self.client.get(reverse('inbox'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hi')

    def test_notification_creation_on_message(self):
        self.client.login(username='user1', password='password')
        self.client.post(reverse('send_message'), {
            'recipient': self.user2.id,
            'subject': 'Another Message',
            'body': 'Testing notifications.'
        })
        self.assertTrue(Notification.objects.filter(recipient=self.user2).exists())

    def test_notification_list_view(self):
        Notification.objects.create(recipient=self.user1, message='You have a new badge!')
        self.client.login(username='user1', password='password')
        response = self.client.get(reverse('notifications'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'You have a new badge!')
