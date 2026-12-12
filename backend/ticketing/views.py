
from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib.auth import authenticate
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from rest_framework_simplejwt.tokens import RefreshToken

from .models import Event, Booking
from .serializers import RegisterSerializer, EventSerializer


# ---------------- AUTHENTICATION ----------------

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message": "User registered successfully."},
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response(
            {"error": "Username and password are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(
        request,
        username=username,
        password=password
    )

    if user is None:
        return Response(
            {"error": "Invalid username or password."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)

    return Response(
        {
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        },
        status=status.HTTP_200_OK
    )


# ---------------- EVENT HELPER ----------------

def event_to_dict(event):
    return {
        "id": event.id,
        "event_code": event.event_code,
        "name": event.name,
        "venue": event.venue,
        "category": event.category,
        "date_time": event.date_time.isoformat(),
        "ticket_price": str(event.ticket_price),
        "seats_available": event.seats_available
    }


# ---------------- EVENTS: GET AND CREATE ----------------

@api_view(['GET', 'POST'])
def events_collection(request):

    if request.method == 'GET':
        events = Event.objects.filter(
            date_time__gt=timezone.now()
        ).order_by('date_time')

        return Response([
            event_to_dict(event) for event in events
        ])

    # Only authenticated admins can create events.
    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication credentials were not provided."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if not request.user.is_staff:
        return Response(
            {"error": "Only admins can create events."},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = EventSerializer(data=request.data)

    if serializer.is_valid():
        event = serializer.save()

        return Response(
            EventSerializer(event).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# ---------------- SEARCH EVENTS ----------------

@api_view(['GET'])
@permission_classes([AllowAny])
def search_events(request):

    events = Event.objects.filter(
        date_time__gt=timezone.now()
    )

    # General search by event name, venue or category.
    search = request.query_params.get('search')

    if search:
        events = events.filter(
            Q(name__icontains=search) |
            Q(venue__icontains=search) |
            Q(category__icontains=search)
        )

    # Individual search filters.
    name = request.query_params.get('name')
    venue = request.query_params.get('venue')
    category = request.query_params.get('category')
    event_date = request.query_params.get('date')
    min_price = request.query_params.get('min_price')
    max_price = request.query_params.get('max_price')

    if name:
        events = events.filter(name__icontains=name)

    if venue:
        events = events.filter(venue__icontains=venue)

    if category:
        events = events.filter(category__icontains=category)

    if event_date:
        try:
            date.fromisoformat(event_date)
        except ValueError:
            return Response(
                {
                    "error": "Please provide a valid date in YYYY-MM-DD format."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        events = events.filter(date_time__date=event_date)

    minimum = None
    maximum = None

    if min_price:
        try:
            minimum = Decimal(min_price)

            if not minimum.is_finite() or minimum < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            return Response(
                {
                    "error": "Minimum price must be a valid non-negative number."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        events = events.filter(ticket_price__gte=minimum)

    if max_price:
        try:
            maximum = Decimal(max_price)

            if not maximum.is_finite() or maximum < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            return Response(
                {
                    "error": "Maximum price must be a valid non-negative number."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        events = events.filter(ticket_price__lte=maximum)

    if minimum is not None and maximum is not None and minimum > maximum:
        return Response(
            {
                "error": "Minimum price cannot be greater than maximum price."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    events = events.order_by('date_time')

    return Response([
        event_to_dict(event) for event in events
    ])


# ---------------- ADMIN: UPDATE AND DELETE EVENT ----------------

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAdminUser])
def manage_event(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    if request.method == 'PUT':
        serializer = EventSerializer(
            event,
            data=request.data
        )

        if serializer.is_valid():
            updated_event = serializer.save()

            return Response(
                EventSerializer(updated_event).data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    event.delete()

    return Response(
        status=status.HTTP_204_NO_CONTENT
    )


# ---------------- ADMIN: ADD EVENT SEATS ----------------

@api_view(['POST'])
@permission_classes([IsAdminUser])
def add_event_seats(request, event_id):

    seats = request.data.get('seats')

    if isinstance(seats, bool) or not isinstance(seats, int) or seats < 1:
        return Response(
            {"error": "Seats must be a positive integer."},
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic():
        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=event_id
        )

        event.seats_available += seats
        event.save(update_fields=['seats_available'])

    return Response(
        {
            "message": "Seats added successfully.",
            "seats_available": event.seats_available
        },
        status=status.HTTP_200_OK
    )


# ---------------- BOOK EVENT ----------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def book_event(request, event_id):

    tickets = request.data.get('tickets')

    if isinstance(tickets, bool) or not isinstance(tickets, int) or tickets < 1:
        return Response(
            {"error": "Tickets must be a positive integer."},
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic():
        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=event_id
        )

        if event.date_time <= timezone.now():
            return Response(
                {"error": "Cannot book a past or started event."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if tickets > event.seats_available:
            return Response(
                {"error": "Not enough seats available."},
                status=status.HTTP_400_BAD_REQUEST
            )

        total_price = event.ticket_price * tickets

        booking = Booking.objects.create(
            user=request.user,
            event=event,
            tickets=tickets,
            total_price=total_price
        )

        event.seats_available -= tickets
        event.save(update_fields=['seats_available'])

    return Response(
        {
            "message": "Tickets booked successfully.",
            "booking_id": booking.id,
            "event": event.name,
            "tickets": booking.tickets,
            "total_price": str(booking.total_price),
            "status": booking.status,
            "seats_remaining": event.seats_available
        },
        status=status.HTTP_201_CREATED
    )


# ---------------- MY BOOKINGS ----------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_bookings(request):

    bookings = Booking.objects.filter(
        user=request.user
    ).select_related('event').order_by('-booked_at')

    data = []

    for booking in bookings:
        data.append({
            "id": booking.id,
            "event": booking.event.name,
            "event_code": booking.event.event_code,
            "venue": booking.event.venue,
            "date_time": booking.event.date_time.isoformat(),
            "tickets": booking.tickets,
            "total_price": str(booking.total_price),
            "booked_at": booking.booked_at.isoformat(),
            "status": booking.status
        })

    return Response(data, status=status.HTTP_200_OK)


# ---------------- CANCEL BOOKING ----------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_booking(request, booking_id):

    with transaction.atomic():
        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            id=booking_id
        )

        if booking.user_id != request.user.id:
            return Response(
                {
                    "error": "You cannot cancel another user's booking."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status == 'cancelled':
            return Response(
                {
                    "error": "This booking is already cancelled."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=booking.event_id
        )

        if event.date_time <= timezone.now():
            return Response(
                {
                    "error": "Cannot cancel after the event has started."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        event.seats_available += booking.tickets
        event.save(update_fields=['seats_available'])

        booking.status = 'cancelled'
        booking.save(update_fields=['status'])

    return Response(
        {
            "message": "Booking cancelled successfully.",
            "booking_id": booking.id,
            "status": booking.status,
            "seats_available": event.seats_available
        },
        status=status.HTTP_200_OK
    )
