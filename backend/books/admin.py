
from django.contrib import admin
from .models import Book, BookReview


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'isbn', 'category', 'quantity')
    list_filter = ('category',)
    search_fields = ('title', 'author', 'isbn')
    ordering = ('title',)


@admin.register(BookReview)
class BookReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('book__title', 'user__name', 'comment')
    ordering = ('-created_at',)
