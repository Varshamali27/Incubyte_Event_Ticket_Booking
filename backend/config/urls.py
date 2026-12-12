
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from ticketing.views import (
    register_user,
    login_user,
    upcoming_events,
    search_events,
    book_event,
    cancel_booking,
    my_bookings,
)


urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/auth/register', register_user, name='register'),
    path('api/auth/login', login_user, name='login'),
    path('api/auth/refresh', TokenRefreshView.as_view(), name='token_refresh'),

    path('api/events/search', search_events, name='search_events'),
    path('api/events', upcoming_events, name='upcoming_events'),

    path(
        'api/events/<int:event_id>/book',
        book_event,
        name='book_event'
    ),

    path(
        'api/bookings/me',
        my_bookings,
        name='my_bookings'
    ),

    path(
        'api/bookings/<int:booking_id>/cancel',
        cancel_booking,
        name='cancel_booking'
    ),
]
