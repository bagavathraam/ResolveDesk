from django.contrib import admin
from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'customer',
        'assigned_to',
        'status',
        'priority',
        'created_at',
    )

    list_filter = (
        'status',
        'priority',
        'created_at',
    )

    search_fields = (
        'title',
        'description',
        'customer__username',
        'assigned_to__username',
    )

    list_editable = (
        'assigned_to',
        'status',
        'priority',
    )

    ordering = ('-created_at',)
