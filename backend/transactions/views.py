
import json
from datetime import date, timedelta
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.utils import timezone
from .models import Transaction
from accounts.models import Profile
from books.models import Book


@csrf_exempt
def issue_book(request):

    if request.method != 'POST':
        return JsonResponse(
            {'error': 'Method not allowed'},
            status=405
        )

    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            return JsonResponse({
                'error': 'Invalid request data'
            }, status=400)

        issue_date = date.fromisoformat(data['issue_date'])
        due_date = date.fromisoformat(data['due_date'])

        if due_date < issue_date:
            return JsonResponse({
                'error': 'Due date cannot be before issue date'
            }, status=400)

        with transaction.atomic():
            if not request.user.is_authenticated:
                return JsonResponse(
                    {'error': 'Authentication required'},
                    status=401
                )
            student = Profile.objects.get(user=request.user, role='student')
            book = Book.objects.select_for_update().get(id=data['book_id'])

            if book.quantity <= 0:
                return JsonResponse({
                    'error': 'Book is out of stock'
                }, status=400)

            book.quantity -= 1
            book.save()

            record = Transaction.objects.create(
                user=student,
                book=book,
                issue_date=issue_date,
                due_date=due_date
            )

        return JsonResponse({
            'message': 'Book issued successfully!',
            'transaction_id': record.id
        }, status=201)

    except Profile.DoesNotExist:
        return JsonResponse({
            'error': 'Only students can borrow books'
        }, status=403)

    except Book.DoesNotExist:
        return JsonResponse({
            'error': 'Book not found'
        }, status=404)

    except (KeyError, ValueError, json.JSONDecodeError):
        return JsonResponse({
            'error': 'Invalid request data'
        }, status=400)

    
@csrf_exempt
def return_book(request, transaction_id):

    if request.method != 'POST':
        return JsonResponse(
            {'error': 'Method not allowed'},
            status=405
        )

    try:
        with transaction.atomic():

            record = Transaction.objects.select_for_update().get(
                id=transaction_id
            )

            if record.status == 'returned':
                return JsonResponse({
                    'error': 'Book has already been returned'
                }, status=400)

            record.status = 'returned'
            record.return_date = timezone.localdate()
            record.save()

            book = Book.objects.select_for_update().get(
                id=record.book_id
            )

            book.quantity += 1
            book.save()

        return JsonResponse({
            'message': 'Book returned successfully!'
        })

    except Transaction.DoesNotExist:
        return JsonResponse({
            'error': 'Transaction not found'
        }, status=404)
    
def issued_books(request):

    if request.method != 'GET':
        return JsonResponse(
            {'error': 'Method not allowed'},
            status=405
        )

    records = Transaction.objects.select_related(
        'user', 'book'
    ).all().order_by('-issue_date')

    data = []

    for record in records:
        data.append({
            'id': record.id,
            'student': record.user.name,
            'book': record.book.title,
            'issue_date': record.issue_date,
            'due_date': record.due_date,
            'return_date': record.return_date,
            'status': record.status
        })

    return JsonResponse(data, safe=False)


def my_books(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return JsonResponse({'error': 'Profile not found'}, status=404)

    records = Transaction.objects.select_related('book').filter(
        user=profile
    ).order_by('-issue_date')

    return JsonResponse([{
        'id': record.id,
        'book_id': record.book_id,
        'book': record.book.title,
        'author': record.book.author,
        'issue_date': record.issue_date,
        'due_date': record.due_date,
        'return_date': record.return_date,
        'status': record.status,
    } for record in records], safe=False)


def notifications(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    profile = Profile.objects.filter(user=request.user, role='student').first()
    if profile is None:
        return JsonResponse(
            {'error': 'Only students have borrowing reminders.'},
            status=403
        )

    today = timezone.localdate()
    records = Transaction.objects.select_related('book').filter(
        user=profile,
        status='issued',
        due_date__lte=today + timedelta(days=3)
    ).order_by('due_date')

    reminders = []
    for record in records:
        days_remaining = (record.due_date - today).days
        reminder_type = 'overdue' if days_remaining < 0 else 'due_soon'
        reminders.append({
            'transaction_id': record.id,
            'book_id': record.book_id,
            'book': record.book.title,
            'due_date': record.due_date,
            'type': reminder_type,
            'days_remaining': days_remaining,
            'days_overdue': abs(days_remaining) if days_remaining < 0 else 0,
        })

    return JsonResponse({
        'notifications': reminders,
        'overdue_count': sum(item['type'] == 'overdue' for item in reminders),
        'due_soon_count': sum(item['type'] == 'due_soon' for item in reminders),
    })
