
from django.contrib.auth import get_user_model
from rest_framework import serializers

from ticketing.models import Event

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            'id',
            'event_code',
            'name',
            'venue',
            'category',
            'date_time',
            'ticket_price',
            'seats_available',
        ]
