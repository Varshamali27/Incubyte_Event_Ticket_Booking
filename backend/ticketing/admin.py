
from django.contrib import admin
from .models import Event, Booking


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'event_code',
        'name',
        'venue',
        'category',
        'date_time',
        'ticket_price',
        'seats_available',
    )
    search_fields = ('event_code', 'name', 'venue', 'category')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'event',
        'tickets',
        'total_price',
        'booked_at',
        'status',
    )
    list_filter = ('status',)
