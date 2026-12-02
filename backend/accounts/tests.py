import json

from django.contrib.auth.models import User
from django.test import TestCase

from .models import Profile


class AccountSessionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='session-student',
            email='session-student@example.com',
            password='test-password'
        )
        self.profile = Profile.objects.create(
            user=self.user,
            name='Session Student',
            role='student'
        )

    def test_login_current_user_and_logout(self):
        login_response = self.client.post(
            '/api/login/',
            data=json.dumps({
                'email': self.user.email,
                'password': 'test-password',
                'role': 'student'
            }),
            content_type='application/json'
        )

        self.assertEqual(login_response.status_code, 200)
        current_user = self.client.get('/api/me/')
        self.assertEqual(current_user.status_code, 200)
        self.assertEqual(current_user.json()['id'], self.profile.id)

        logout_response = self.client.post('/api/logout/')
        self.assertEqual(logout_response.status_code, 200)
        self.assertEqual(self.client.get('/api/me/').status_code, 401)

    def test_invalid_login_does_not_create_session(self):
        response = self.client.post(
            '/api/login/',
            data=json.dumps({
                'email': self.user.email,
                'password': 'wrong-password',
                'role': 'student'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(self.client.get('/api/me/').status_code, 401)
