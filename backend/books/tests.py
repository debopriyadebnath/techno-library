import json

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import Profile
from .models import Book, BookReview


class BookReviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='review-student',
            email='review-student@example.com',
            password='test-password'
        )
        self.profile = Profile.objects.create(
            user=self.user,
            name='Review Student',
            role='student'
        )
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='review-001',
            category='Fiction',
            quantity=2
        )
        self.url = f'/api/books/{self.book.id}/reviews/'

    def test_student_can_create_update_and_read_one_review(self):
        self.assertEqual(self.client.post(
            self.url,
            data=json.dumps({'rating': 5, 'comment': 'Excellent'}),
            content_type='application/json'
        ).status_code, 401)

        self.client.force_login(self.user)
        create_response = self.client.post(
            self.url,
            data=json.dumps({'rating': 5, 'comment': 'Excellent'}),
            content_type='application/json'
        )

        self.assertEqual(create_response.status_code, 201)
        self.assertEqual(BookReview.objects.filter(book=self.book).count(), 1)

        read_response = self.client.get(self.url)
        self.assertEqual(read_response.status_code, 200)
        self.assertEqual(read_response.json()['current_review']['rating'], 5)
        self.assertEqual(read_response.json()['review_count'], 1)

        update_response = self.client.post(
            self.url,
            data=json.dumps({'rating': 4, 'comment': 'Still very good'}),
            content_type='application/json'
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(BookReview.objects.filter(book=self.book).count(), 1)
        self.assertEqual(
            self.client.get('/api/books/').json()[0]['average_rating'],
            4
        )

    def test_invalid_ratings_are_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(
            self.url,
            data=json.dumps({'rating': 6, 'comment': 'Out of range'}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(BookReview.objects.exists())
