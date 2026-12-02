
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from accounts.models import Profile


class Book(models.Model):

    title = models.CharField(max_length=150)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=30, unique=True)
    category = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title


class BookReview(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='book_reviews'
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('book', 'user'),
                name='unique_review_per_book_and_student'
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=5),
                name='book_review_rating_1_to_5'
            ),
        ]

    def __str__(self):
        return f'{self.book.title} - {self.user.name} ({self.rating}/5)'
