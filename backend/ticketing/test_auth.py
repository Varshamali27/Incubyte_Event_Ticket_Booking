
import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient


User = get_user_model()


@pytest.mark.django_db
def test_user_can_register():
    client = APIClient()

    response = client.post(
        "/api/auth/register",
        {
            "username": "varsha",
            "email": "varsha@example.com",
            "password": "StrongPass123!",
        },
        format="json"
    )

    assert response.status_code == 201
    assert User.objects.filter(username="varsha").exists()


@pytest.mark.django_db
def test_user_password_is_saved_hashed():
    client = APIClient()

    client.post(
        "/api/auth/register",
        {
            "username": "varsha",
            "email": "varsha@example.com",
            "password": "StrongPass123!",
        },
        format="json"
    )

    user = User.objects.get(username="varsha")

    assert user.password != "StrongPass123!"
    assert user.check_password("StrongPass123!")


@pytest.mark.django_db
def test_user_cannot_register_with_existing_username():
    User.objects.create_user(
        username="varsha",
        email="old@example.com",
        password="OldPass123!"
    )

    client = APIClient()

    response = client.post(
        "/api/auth/register",
        {
            "username": "varsha",
            "email": "new@example.com",
            "password": "NewPass123!",
        },
        format="json"
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_user_can_login_and_receive_jwt_tokens():
    User.objects.create_user(
        username="varsha",
        email="varsha@example.com",
        password="StrongPass123!"
    )

    client = APIClient()

    response = client.post(
        "/api/auth/login",
        {
            "username": "varsha",
            "password": "StrongPass123!",
        },
        format="json"
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_user_cannot_login_with_wrong_password():
    User.objects.create_user(
        username="varsha",
        email="varsha@example.com",
        password="StrongPass123!"
    )

    client = APIClient()

    response = client.post(
        "/api/auth/login",
        {
            "username": "varsha",
            "password": "WrongPass123!",
        },
        format="json"
    )

    assert response.status_code == 401
