
import pytest
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APIClient

from ticketing.models import Event


def create_event(
    event_code="EVT001",
    name="Python Developer Meetup",
    venue="Pune",
    category="Technology",
    days=10,
    price=499,
    seats=50,
):
    return Event.objects.create(
        event_code=event_code,
        name=name,
        venue=venue,
        category=category,
        date_time=timezone.now() + timedelta(days=days),
        ticket_price=price,
        seats_available=seats,
    )


@pytest.mark.django_db
def test_event_can_be_created():
    event = create_event()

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
    create_event(
        event_code="UPCOMING01",
        name="Upcoming Python Meetup",
        days=5,
    )

    create_event(
        event_code="PAST01",
        name="Past Python Meetup",
        days=-5,
    )

    client = APIClient()
    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Upcoming Python Meetup"


@pytest.mark.django_db
def test_user_can_search_events_by_name():
    create_event(
        event_code="NAME01",
        name="Python Developer Meetup",
    )

    create_event(
        event_code="NAME02",
        name="Java Workshop",
    )

    client = APIClient()
    response = client.get("/api/events/search?name=Python")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Python Developer Meetup"


@pytest.mark.django_db
def test_user_can_search_events_by_venue():
    create_event(
        event_code="VENUE01",
        name="Pune Meetup",
        venue="Pune",
    )

    create_event(
        event_code="VENUE02",
        name="Mumbai Meetup",
        venue="Mumbai",
    )

    client = APIClient()
    response = client.get("/api/events/search?venue=Pune")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["venue"] == "Pune"


@pytest.mark.django_db
def test_user_can_search_events_by_category():
    create_event(
        event_code="CAT01",
        name="Music Concert",
        category="Music",
    )

    create_event(
        event_code="CAT02",
        name="Coding Meetup",
        category="Technology",
    )

    client = APIClient()
    response = client.get("/api/events/search?category=Music")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["category"] == "Music"


@pytest.mark.django_db
def test_user_can_search_events_by_date():
    event = create_event(
        event_code="DATE01",
        name="Date Search Event",
    )

    event_date = event.date_time.date().isoformat()

    create_event(
        event_code="DATE02",
        name="Another Date Event",
        days=20,
    )

    client = APIClient()
    response = client.get(f"/api/events/search?date={event_date}")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Date Search Event"


@pytest.mark.django_db
def test_user_can_search_events_by_price_range():
    create_event(
        event_code="PRICE01",
        name="Affordable Event",
        price=300,
    )

    create_event(
        event_code="PRICE02",
        name="Premium Event",
        price=1000,
    )

    client = APIClient()
    response = client.get(
        "/api/events/search?min_price=200&max_price=500"
    )

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Affordable Event"


@pytest.mark.django_db
def test_user_can_combine_event_search_filters():
    create_event(
        event_code="COMBINE01",
        name="Python Meetup Pune",
        venue="Pune",
        category="Technology",
        price=499,
    )

    create_event(
        event_code="COMBINE02",
        name="Python Meetup Mumbai",
        venue="Mumbai",
        category="Technology",
        price=499,
    )

    client = APIClient()
    response = client.get(
        "/api/events/search?name=Python&venue=Pune&category=Technology"
    )

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["venue"] == "Pune"
