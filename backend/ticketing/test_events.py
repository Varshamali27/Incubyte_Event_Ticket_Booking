
import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone
from datetime import timedelta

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
