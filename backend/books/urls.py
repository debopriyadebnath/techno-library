from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('stats/', views.dashboard_stats, name='dashboard_stats'),
    path('<int:book_id>/reviews/', views.book_reviews, name='book_reviews'),
    path('<int:book_id>/', views.book_detail, name='book_detail'),
]