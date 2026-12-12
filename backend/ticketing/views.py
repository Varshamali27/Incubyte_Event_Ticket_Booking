
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Event, Booking


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def book_event(request, event_id):
    tickets = request.data.get('tickets')

    # Validate ticket quantity.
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

        # Check whether the event has already started.
        if event.date_time <= timezone.now():
            return Response(
                {"error": "Cannot book a past or started event."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check available seats.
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

        # Only the booking owner can cancel.
        if booking.user_id != request.user.id:
            return Response(
                {"error": "You cannot cancel another user's booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Prevent cancelling twice.
        if booking.status == 'cancelled':
            return Response(
                {"error": "This booking is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=booking.event_id
        )

        # Cancellation is allowed only before the event starts.
        if event.date_time <= timezone.now():
            return Response(
                {"error": "Cannot cancel after the event has started."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Restore the available seats.
        event.seats_available += booking.tickets
        event.save(update_fields=['seats_available'])

        # Update booking status.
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
