# notifications/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import IntegrityError

from .models import Notification
from .serializers import NotificationCreateSerializer
from .tasks import send_notification_task


class NotificationCreateView(APIView):

    def post(self, request):
        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            notification = serializer.save()

            # enqueue async processing
            send_notification_task.delay(str(notification.id))

            return Response({"message": "queued"}, status=status.HTTP_201_CREATED)

        except IntegrityError:
            return Response(
                {"message": "duplicate notification"},
                status=status.HTTP_200_OK
            )