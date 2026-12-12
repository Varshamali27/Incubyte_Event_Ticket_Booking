
import pytest
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from ticketing.models import Event, Booking


@pytest.mark.django_db
def test_user_can_book_tickets():
    User = get_user_model()
    user = User.objects.create_user(
        username="bookuser",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT001",
        name="Python Conference",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=500,
        seats_available=10,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 2},
        format="json"
    )

    event.refresh_from_db()

    assert response.status_code == 201
    assert response.data["tickets"] == 2
    assert event.seats_available == 8


@pytest.mark.django_db
def test_user_cannot_book_more_tickets_than_available():
    User = get_user_model()
    user = User.objects.create_user(
        username="limiteduser",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT002",
        name="Django Meetup",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=400,
        seats_available=2,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 3},
        format="json"
    )

    event.refresh_from_db()

    assert response.status_code == 400
    assert event.seats_available == 2


@pytest.mark.django_db
def test_user_cannot_book_zero_tickets():
    User = get_user_model()
    user = User.objects.create_user(
        username="zerouser",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT003",
        name="Java Meetup",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=300,
        seats_available=10,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 0},
        format="json"
    )

    event.refresh_from_db()

    assert response.status_code == 400
    assert event.seats_available == 10


@pytest.mark.django_db
def test_user_can_cancel_own_booking():
    User = get_user_model()
    user = User.objects.create_user(
        username="canceluser",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT005",
        name="Python Conference",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=500,
        seats_available=10,
    )

    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=2,
        total_price=1000,
    )

    event.seats_available = 8
    event.save()

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel"
    )

    event.refresh_from_db()
    booking.refresh_from_db()

    assert response.status_code == 200
    assert booking.status == "cancelled"
    assert event.seats_available == 10


@pytest.mark.django_db
def test_user_cannot_cancel_another_users_booking():
    User = get_user_model()

    owner = User.objects.create_user(
        username="bookingowner",
        password="testpassword123"
    )

    other_user = User.objects.create_user(
        username="otheruser",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT006",
        name="Django Meetup",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=400,
        seats_available=8,
    )

    booking = Booking.objects.create(
        user=owner,
        event=event,
        tickets=2,
        total_price=800,
    )

    client = APIClient()
    client.force_authenticate(user=other_user)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel"
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_user_cannot_cancel_booking_twice():
    User = get_user_model()
    user = User.objects.create_user(
        username="doublecancel",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT007",
        name="Java Conference",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=500,
        seats_available=8,
    )

    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=2,
        total_price=1000,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    first_response = client.post(
        f"/api/bookings/{booking.id}/cancel"
    )

    second_response = client.post(
        f"/api/bookings/{booking.id}/cancel"
    )

    event.refresh_from_db()

    assert first_response.status_code == 200
    assert second_response.status_code == 400
    assert event.seats_available == 10


@pytest.mark.django_db
def test_user_cannot_cancel_booking_after_event_starts():
    User = get_user_model()
    user = User.objects.create_user(
        username="latecancel",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT008",
        name="Python Workshop",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() - timedelta(hours=1),
        ticket_price=300,
        seats_available=8,
    )

    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=2,
        total_price=600,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel"
    )

    event.refresh_from_db()
    booking.refresh_from_db()

    assert response.status_code == 400
    assert event.seats_available == 8
    assert booking.status == "confirmed"
