
from django.db import models
from accounts.models import Profile
from books.models import Book


class Transaction(models.Model):

    STATUS_CHOICES = [
        ('issued', 'Issued'),
        ('returned', 'Returned'),
    ]

    user = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )

    issue_date = models.DateField()
    due_date = models.DateField()
    return_date = models.DateField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='issued'
    )

    def __str__(self):
        return f"{self.book.title} - {self.user.name}"
