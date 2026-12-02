from django.urls import path
from . import views

urlpatterns = [
    path('issue/', views.issue_book, name='issue_book'),
    path(
        'return/<int:transaction_id>/',
        views.return_book,
        name='return_book'
    ),
    path('issued/', views.issued_books, name='issued_books'),
    path('my-books/', views.my_books, name='my_books'),
    path('notifications/', views.notifications, name='notifications'),
]