
import json
from django.db import models
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError
from django.db.models import Avg, Count
from .models import Book, BookReview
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
        books = Book.objects.annotate(
            average_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        ).values()

        return JsonResponse(
            [
                {
                    **book,
                    'average_rating': round(book['average_rating'] or 0, 1),
                }
                for book in books
            ],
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
def book_reviews(request, book_id):
    if request.method not in ('GET', 'POST'):
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        book = Book.objects.get(id=book_id)
    except Book.DoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)

    if request.method == 'GET':
        reviews = list(
            BookReview.objects.filter(book=book)
            .select_related('user')
            .order_by('-created_at')
            .values(
                'id',
                'rating',
                'comment',
                'created_at',
                name=models.F('user__name')
            )
        )
        current_review = None
        if request.user.is_authenticated:
            current_review = BookReview.objects.filter(
                book=book,
                user__user=request.user,
                user__role='student'
            ).values('id', 'rating', 'comment').first()

        return JsonResponse({
            'average_rating': round(
                BookReview.objects.filter(book=book).aggregate(
                    average=Avg('rating')
                )['average'] or 0,
                1
            ),
            'review_count': len(reviews),
            'reviews': reviews,
            'current_review': current_review,
        })

    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required.'}, status=401)

    profile = Profile.objects.filter(
        user=request.user,
        role='student'
    ).first()
    if profile is None:
        return JsonResponse(
            {'error': 'Only students can submit book reviews.'},
            status=403
        )

    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            raise ValueError
        rating = data.get('rating')
        comment = data.get('comment', '')
        if (
            isinstance(rating, bool)
            or not isinstance(rating, int)
            or not 1 <= rating <= 5
            or not isinstance(comment, str)
            or len(comment.strip()) > 500
        ):
            raise ValueError
        comment = comment.strip()
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Enter a rating from 1 to 5 and a review under 500 characters.'}, status=400)

    review, created = BookReview.objects.update_or_create(
        book=book,
        user=profile,
        defaults={'rating': rating, 'comment': comment}
    )
    summary = BookReview.objects.filter(book=book).aggregate(
        average=Avg('rating'),
        count=Count('id')
    )
    return JsonResponse({
        'message': 'Review submitted successfully.',
        'review': {
            'id': review.id,
            'rating': review.rating,
            'comment': review.comment,
        },
        'average_rating': round(summary['average'] or 0, 1),
        'review_count': summary['count'],
    }, status=201 if created else 200)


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
