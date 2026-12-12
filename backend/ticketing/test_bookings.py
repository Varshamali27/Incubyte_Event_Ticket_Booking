
import pytest
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from ticketing.models import Event


@pytest.mark.django_db
def test_user_can_book_tickets():
    User = get_user_model()

    user = User.objects.create_user(
        username="testuser",
        password="testpassword123"
    )

    event = Event.objects.create(
        event_code="EVT002",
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

    assert response.status_code == 201

    event.refresh_from_db()
    assert event.seats_available == 8
