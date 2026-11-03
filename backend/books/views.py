
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError
from .models import Book
from accounts.models import Profile
from transactions.models import Transaction
from django.db.models import Sum
from django.utils import timezone


def _validate_book_data(data, existing_book=None):
    if not isinstance(data, dict):
        raise ValueError

    fields = ('title', 'author', 'isbn', 'category')
    values = {
        field: data.get(
            field,
            getattr(existing_book, field) if existing_book else None
        )
        for field in fields
    }

    if any(not isinstance(value, str) or not value.strip() for value in values.values()):
        raise ValueError

    quantity = data.get(
        'quantity',
        existing_book.quantity if existing_book else 1
    )
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
        raise ValueError

    values['quantity'] = quantity
    return values


@csrf_exempt
def book_list(request):

    # GET: Display all books
    if request.method == 'GET':
        books = Book.objects.all().values()

        return JsonResponse(
            list(books),
            safe=False
        )

    # POST: Add a new book
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            book_data = _validate_book_data(data)

            book = Book.objects.create(**book_data)

            return JsonResponse({
                'message': 'Book added successfully!',
                'book_id': book.id
            }, status=201)

        except IntegrityError:
            return JsonResponse({
                'error': 'A book with this ISBN already exists'
            }, status=400)
        except (ValueError, json.JSONDecodeError):
            return JsonResponse({
                'error': 'Invalid book data'
            }, status=400)

    return JsonResponse({
        'error': 'Method not allowed'
    }, status=405)

@csrf_exempt
def book_detail(request, book_id):

    try:
        book = Book.objects.get(id=book_id)
    except Book.DoesNotExist:
        return JsonResponse({
            'error': 'Book not found'
        }, status=404)

    # UPDATE BOOK
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            book_data = _validate_book_data(data, book)
            for field, value in book_data.items():
                setattr(book, field, value)

            book.save()

            return JsonResponse({
                'message': 'Book updated successfully!'
            })

        except IntegrityError:
            return JsonResponse({
                'error': 'A book with this ISBN already exists'
            }, status=400)
        except (ValueError, json.JSONDecodeError):
            return JsonResponse({
                'error': 'Invalid data'
            }, status=400)

    # DELETE BOOK
    elif request.method == 'DELETE':
        book.delete()

        return JsonResponse({
            'message': 'Book deleted successfully!'
        })

    return JsonResponse({
        'error': 'Method not allowed'
    }, status=405)

def dashboard_stats(request):

    total_books = Book.objects.aggregate(
        total=Sum('quantity')
    )['total'] or 0

    total_titles = Book.objects.count()

    total_students = Profile.objects.filter(
        role='student'
    ).count()

    issued_books = Transaction.objects.filter(
        status='issued'
    ).count()

    returned_books = Transaction.objects.filter(
        status='returned'
    ).count()
    overdue_books = Transaction.objects.filter(
        status='issued',
        due_date__lt=timezone.localdate()
    ).count()

    return JsonResponse({
        'total_books': total_books,
        'total_titles': total_titles,
        'total_students': total_students,
        'issued_books': issued_books,
        'returned_books': returned_books
        , 'overdue_books': overdue_books
    })
