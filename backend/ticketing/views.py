
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import Event, Booking


@api_view(['GET'])
@permission_classes([AllowAny])
def list_upcoming_events(request):
    events = Event.objects.filter(
        date_time__gt=timezone.now()
    ).order_by('date_time')

    event_data = []

    for event in events:
        event_data.append({
            "id": event.id,
            "event_code": event.event_code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "date_time": event.date_time.isoformat(),
            "ticket_price": str(event.ticket_price),
            "seats_available": event.seats_available,
        })

    return Response(event_data, status=status.HTTP_200_OK)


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
                {"error": "You cannot cancel another user's booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status == 'cancelled':
            return Response(
                {"error": "This booking is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=booking.event_id
        )

        if event.date_time <= timezone.now():
            return Response(
                {"error": "Cannot cancel after the event has started."},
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
