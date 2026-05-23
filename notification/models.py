
import uuid
from django.db import models


class NotificationStatus(models.TextChoices):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SENT = "SENT"
    FAILED = "FAILED"


class NotificationChannel(models.TextChoices):
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"


class Notification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user_id = models.IntegerField()

    channel = models.CharField(max_length=20, choices=NotificationChannel.choices)

    title = models.CharField(max_length=255, null=True, blank=True)
    message = models.TextField()

    idempotency_key = models.CharField(max_length=255, unique=True,db_index=True)

    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING
    )

    retry_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)