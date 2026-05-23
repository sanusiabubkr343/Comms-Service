
from rest_framework import serializers
from .models import Notification


class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "user_id",
            "channel",
            "title",
            "message",
            "idempotency_key"
        ]

