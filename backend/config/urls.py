
from django.contrib import admin
from django.urls import path

from ticketing.views import (
    book_event,
    cancel_booking,
    list_upcoming_events,
)


urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'api/events',
        list_upcoming_events,
        name='list_upcoming_events'
    ),

    path(
        'api/events/<int:event_id>/book',
        book_event,
        name='book_event'
    ),

    path(
        'api/bookings/<int:booking_id>/cancel',
        cancel_booking,
        name='cancel_booking'
    ),
]
