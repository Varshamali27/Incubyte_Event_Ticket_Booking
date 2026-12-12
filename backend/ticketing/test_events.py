
import pytest
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APIClient

from ticketing.models import Event


@pytest.mark.django_db
def test_event_can_be_created():
    event = Event.objects.create(
        event_code="EVT001",
        name="Python Developer Meetup",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=499,
        seats_available=50,
    )

    assert event.name == "Python Developer Meetup"
    assert event.event_code == "EVT001"
    assert event.seats_available == 50


@pytest.mark.django_db
def test_event_code_must_be_unique():
    event_time = timezone.now() + timedelta(days=10)

    Event.objects.create(
        event_code="EVT001",
        name="First Event",
        venue="Pune",
        category="Technology",
        date_time=event_time,
        ticket_price=499,
        seats_available=50,
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Event.objects.create(
                event_code="EVT001",
                name="Second Event",
                venue="Mumbai",
                category="Music",
                date_time=event_time,
                ticket_price=599,
                seats_available=30,
            )


@pytest.mark.django_db
def test_user_can_view_upcoming_events():
    Event.objects.create(
        event_code="UPCOMING01",
        name="Upcoming Python Meetup",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=5),
        ticket_price=499,
        seats_available=50,
    )

    Event.objects.create(
        event_code="PAST01",
        name="Past Python Meetup",
        venue="Mumbai",
        category="Technology",
        date_time=timezone.now() - timedelta(days=5),
        ticket_price=399,
        seats_available=20,
    )

    client = APIClient()
    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Upcoming Python Meetup"
