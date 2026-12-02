import json
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from accounts.models import Profile
from books.models import Book
from .models import Transaction


class BorrowingAndNotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='borrower',
            email='borrower@example.com',
            password='test-password'
        )
        self.profile = Profile.objects.create(
            user=self.user,
            name='Borrower',
            role='student'
        )
        self.book = Book.objects.create(
            title='Borrowable Book',
            author='Library Author',
            isbn='borrow-001',
            category='Science',
            quantity=1
        )

    def test_authenticated_student_can_issue_and_read_back_book(self):
        issue_date = timezone.localdate()
        due_date = issue_date + timedelta(days=14)
        payload = {
            'user_id': 999999,
            'book_id': self.book.id,
            'issue_date': issue_date.isoformat(),
            'due_date': due_date.isoformat()
        }

        unauthenticated = self.client.post(
            '/api/transactions/issue/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(unauthenticated.status_code, 401)

        self.client.force_login(self.user)
        response = self.client.post(
            '/api/transactions/issue/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 201)
        record = Transaction.objects.get(id=response.json()['transaction_id'])
        self.book.refresh_from_db()
        self.assertEqual(record.user, self.profile)
        self.assertEqual(self.book.quantity, 0)
        self.assertEqual(self.client.get(
            '/api/transactions/my-books/'
        ).json()[0]['book'], self.book.title)

    def test_student_notifications_distinguish_overdue_and_soon(self):
        today = timezone.localdate()
        for title, due_in, status in (
            ('Overdue Copy', -2, 'issued'),
            ('Due Soon Copy', 2, 'issued'),
            ('Not Due Copy', 8, 'issued'),
            ('Returned Copy', -1, 'returned'),
        ):
            book = Book.objects.create(
                title=title,
                author='Reminder Author',
                isbn=f'{title.lower().replace(" ", "-")}-isbn',
                category='Fiction',
                quantity=0
            )
            Transaction.objects.create(
                user=self.profile,
                book=book,
                issue_date=today - timedelta(days=7),
                due_date=today + timedelta(days=due_in),
                status=status,
                return_date=today if status == 'returned' else None
            )

        self.assertEqual(
            self.client.get('/api/transactions/notifications/').status_code,
            401
        )
        self.client.force_login(self.user)
        response = self.client.get('/api/transactions/notifications/')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['overdue_count'], 1)
        self.assertEqual(data['due_soon_count'], 1)
        self.assertEqual(
            {item['book'] for item in data['notifications']},
            {'Overdue Copy', 'Due Soon Copy'}
        )
