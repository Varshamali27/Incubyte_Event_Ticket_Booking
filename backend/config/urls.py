
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from ticketing.views import (
    register_user,
    login_user,
    events_collection,
    search_events,
    manage_event,
    add_event_seats,
    book_event,
    cancel_booking,
    my_bookings,
)


urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('api/auth/register', register_user, name='register'),
    path('api/auth/login', login_user, name='login'),
    path('api/auth/refresh', TokenRefreshView.as_view(), name='token_refresh'),

    # Events
    path('api/events/search', search_events, name='search_events'),
    path('api/events', events_collection, name='events'),

    # Admin event management
    path('api/events/<int:event_id>', manage_event, name='manage_event'),
    path('api/events/<int:event_id>/add-seats', add_event_seats, name='add_event_seats'),

    # Ticket booking
    path('api/events/<int:event_id>/book', book_event, name='book_event'),

    # User bookings
    path('api/bookings/me', my_bookings, name='my_bookings'),
    path('api/bookings/<int:booking_id>/cancel', cancel_booking, name='cancel_booking'),
]
