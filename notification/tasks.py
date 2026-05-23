# notifications/tasks.py

from celery import shared_task
from django.db import transaction

from .models import Notification, NotificationStatus
from .services import NotificationService


@shared_task(bind=True, max_retries=4)
def send_notification_task(self, notification_id):
    """
    Retry Strategy:
    retry 1: immediate (0)
    retry 2: 1 min (60s)
    retry 3: 5 min (300s)
    retry 4: 30 min (1800s)
    then DLQ (mark as FAILED)
    """
    retry_delays = [0, 60, 300, 1800]
    
    try:
        with transaction.atomic():
            notification = Notification.objects.select_for_update().get(
                id=notification_id
            )

            if notification.status == NotificationStatus.SENT:
                return

            notification.status = NotificationStatus.PROCESSING
            notification.save()

        service = NotificationService()
        service.send(notification)

    except Exception as e:
        notification = Notification.objects.get(id=notification_id)
        notification.retry_count += 1
        notification.save()

        if self.request.retries < self.max_retries:
            countdown = retry_delays[self.request.retries]
            raise self.retry(exc=e, countdown=countdown)
        else:
            # DLQ logic: Mark as FAILED after all retries
            notification.status = NotificationStatus.FAILED
            notification.save()
            print(f"Notification {notification_id} moved to DLQ (Status: FAILED)")


@shared_task
def process_dlq_task():
    """
    Background task to process notifications that have reached the FAILED state (DLQ).
    In a real system, this could:
    1. Send alerts to engineers.
    2. Move them to a separate archival storage.
    3. Generate reports on why they failed.
    """
    failed_notifications = Notification.objects.filter(status=NotificationStatus.FAILED)
    count = failed_notifications.count()
    
    if count > 0:
        print(f"Processing {count} failed notifications from DLQ...")
        # Placeholder for actual DLQ handling logic (e.g. reporting)
        for notification in failed_notifications:
            # Logic here
            pass
            
    return count