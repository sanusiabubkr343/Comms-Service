from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Notification, NotificationChannel
import uuid

class IdempotencyTests(TestCase):
    """
    Idempotency Key Generation:
    The idempotency key can be generated in several ways:
    1. Client-side UUID: The client generates a UUIDv4 and sends it with the request.
    2. Deterministic Hash: SHA256(user_id + message_body + channel).
    
    In these tests, we use random UUIDs to simulate unique requests and reuse 
    them to simulate retries.
    """
    def setUp(self):
        self.client = APIClient()
        self.url = "/notifications/" # Assuming this is the URL based on common patterns

    def test_duplicate_notification_idempotency(self):
        """Test that sending the same idempotency_key twice returns the same result and doesn't create a new record."""
        idempotency_key = str(uuid.uuid4())
        data = {
            "user_id": 1,
            "channel": "EMAIL",
            "title": "Test Title",
            "message": "Test Message",
            "idempotency_key": idempotency_key
        }

        # First request
        response1 = self.client.post(self.url, data)
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Notification.objects.count(), 1)

        # Second request with same idempotency_key
        response2 = self.client.post(self.url, data)
        # Should return 200 OK or 201 with existing data, 
        # based on view implementation it returns 200 OK
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data["message"], "duplicate notification")
        self.assertEqual(Notification.objects.count(), 1)

    def test_different_idempotency_keys_create_different_notifications(self):
        """Test that different idempotency_keys create different records."""
        data1 = {
            "user_id": 1,
            "channel": "EMAIL",
            "title": "Test 1",
            "message": "Message 1",
            "idempotency_key": str(uuid.uuid4())
        }
        data2 = {
            "user_id": 1,
            "channel": "EMAIL",
            "title": "Test 2",
            "message": "Message 2",
            "idempotency_key": str(uuid.uuid4())
        }

        response1 = self.client.post(self.url, data1)
        response2 = self.client.post(self.url, data2)

        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Notification.objects.count(), 2)
