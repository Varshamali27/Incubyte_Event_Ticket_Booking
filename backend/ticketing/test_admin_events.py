
import pytest
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from ticketing.models import Event

User = get_user_model()


@pytest.fixture
def admin_client(db):
    admin = User.objects.create_user(
        username='admin',
        password='adminpass123',
        is_staff=True
    )
    client = APIClient()
    client.force_authenticate(user=admin)
    return client


@pytest.fixture
def normal_client(db):
    user = User.objects.create_user(
        username='normaluser',
        password='userpass123'
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def sample_event(db):
    return Event.objects.create(
        event_code='EVT100',
        name='Python Conference',
        venue='Pune',
        category='Technology',
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=Decimal('500.00'),
        seats_available=100
    )


def valid_event_data():
    return {
        'event_code': 'EVT200',
        'name': 'Django Workshop',
        'venue': 'Mumbai',
        'category': 'Technology',
        'date_time': (timezone.now() + timedelta(days=15)).isoformat(),
        'ticket_price': '750.00',
        'seats_available': 50
    }


@pytest.mark.django_db
def test_admin_can_create_event(admin_client):
    response = admin_client.post(
        '/api/events',
        valid_event_data(),
        format='json'
    )

    assert response.status_code == 201
    assert Event.objects.filter(event_code='EVT200').exists()


@pytest.mark.django_db
def test_normal_user_cannot_create_event(normal_client):
    response = normal_client.post(
        '/api/events',
        valid_event_data(),
        format='json'
    )

    assert response.status_code == 403
    assert Event.objects.count() == 0


@pytest.mark.django_db
def test_admin_can_update_event(admin_client, sample_event):
    response = admin_client.put(
        f'/api/events/{sample_event.id}',
        {
            'event_code': 'EVT100',
            'name': 'Updated Python Conference',
            'venue': 'Mumbai',
            'category': 'Technology',
            'date_time': (timezone.now() + timedelta(days=20)).isoformat(),
            'ticket_price': '600.00',
            'seats_available': 120
        },
        format='json'
    )

    assert response.status_code == 200

    sample_event.refresh_from_db()
    assert sample_event.name == 'Updated Python Conference'
    assert sample_event.venue == 'Mumbai'


@pytest.mark.django_db
def test_normal_user_cannot_update_event(normal_client, sample_event):
    response = normal_client.put(
        f'/api/events/{sample_event.id}',
        valid_event_data(),
        format='json'
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_admin_cannot_use_duplicate_event_code(admin_client, sample_event):
    data = valid_event_data()
    data['event_code'] = sample_event.event_code

    response = admin_client.post(
        '/api/events',
        data,
        format='json'
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_admin_can_delete_event(admin_client, sample_event):
    response = admin_client.delete(
        f'/api/events/{sample_event.id}'
    )

    assert response.status_code == 204
    assert not Event.objects.filter(id=sample_event.id).exists()


@pytest.mark.django_db
def test_normal_user_cannot_delete_event(normal_client, sample_event):
    response = normal_client.delete(
        f'/api/events/{sample_event.id}'
    )

    assert response.status_code == 403
    assert Event.objects.filter(id=sample_event.id).exists()


@pytest.mark.django_db
def test_admin_can_add_seats(admin_client, sample_event):
    response = admin_client.post(
        f'/api/events/{sample_event.id}/add-seats',
        {'seats': 25},
        format='json'
    )

    assert response.status_code == 200

    sample_event.refresh_from_db()
    assert sample_event.seats_available == 125


@pytest.mark.django_db
def test_normal_user_cannot_add_seats(normal_client, sample_event):
    response = normal_client.post(
        f'/api/events/{sample_event.id}/add-seats',
        {'seats': 25},
        format='json'
    )

    assert response.status_code == 403

    sample_event.refresh_from_db()
    assert sample_event.seats_available == 100


@pytest.mark.django_db
def test_admin_cannot_add_zero_seats(admin_client, sample_event):
    response = admin_client.post(
        f'/api/events/{sample_event.id}/add-seats',
        {'seats': 0},
        format='json'
    )

    assert response.status_code == 400

    sample_event.refresh_from_db()
    assert sample_event.seats_available == 100


@pytest.mark.django_db
def test_unauthenticated_user_cannot_create_event(db):
    client = APIClient()

    response = client.post(
        '/api/events',
        valid_event_data(),
        format='json'
    )

    assert response.status_code == 401
