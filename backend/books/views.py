
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Book
from accounts.models import Profile
from transactions.models import Transaction
from django.db.models import Sum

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

            book = Book.objects.create(
                title=data['title'],
                author=data['author'],
                isbn=data['isbn'],
                category=data['category'],
                quantity=data.get('quantity', 1)
            )

            return JsonResponse({
                'message': 'Book added successfully!',
                'book_id': book.id
            }, status=201)

        except (KeyError, ValueError, json.JSONDecodeError):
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

            book.title = data.get('title', book.title)
            book.author = data.get('author', book.author)
            book.isbn = data.get('isbn', book.isbn)
            book.category = data.get('category', book.category)
            book.quantity = data.get('quantity', book.quantity)

            book.save()

            return JsonResponse({
                'message': 'Book updated successfully!'
            })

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

    return JsonResponse({
        'total_books': total_books,
        'total_titles': total_titles,
        'total_students': total_students,
        'issued_books': issued_books,
        'returned_books': returned_books
    })


