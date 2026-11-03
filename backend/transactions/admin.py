
from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'book',
        'issue_date',
        'due_date',
        'return_date',
        'status'
    )

    list_filter = ('status', 'issue_date', 'due_date')
    search_fields = ('user__name', 'book__title')
    ordering = ('-issue_date',)
