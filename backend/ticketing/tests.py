
import pytest
from django.contrib.auth.models import User


@pytest.mark.django_db
def test_user_can_be_created():
    user = User.objects.create_user(
        username="varsha",
        email="varsha@example.com",
        password="testpassword123"
    )

    assert user.username == "varsha"
    assert user.email == "varsha@example.com"
    assert user.check_password("testpassword123")
