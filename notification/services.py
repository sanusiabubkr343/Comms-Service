# notifications/services.py
import logging

from notification.models import NotificationStatus

logger = logging.getLogger(__name__)

class ProviderFailure(Exception):
    pass

class NotificationService:

    def send(self, notification):
        try:
            if notification.channel == "EMAIL":
                return self._send_email(notification)

            if notification.channel == "SMS":
                return self._send_sms(notification)

            if notification.channel == "PUSH":
                return self._send_push(notification)
        except ProviderFailure as e:
            logger.error(f"Provider failed for {notification.channel}: {e}")
            
            # Fallback logic
            if notification.channel == "SMS":
                logger.info(f"Attempting fallback to EMAIL for notification {notification.id}")
                notification.channel = "EMAIL"
                notification.save()
                return self._send_email(notification)
            
            raise e

    def _send_email(self, notification):
        # integrate SES / Sendgrid
        print(f"Sending EMAIL to user {notification.user_id}")
        # Simulate success
        self._mark_sent(notification)

    def _send_sms(self, notification):
        # integrate Twilio / local provider
        try:
            print(f"Attempting SMS via Primary Provider for user {notification.user_id}")
            # Simulate primary failure for demonstration if needed, 
            # but here we'll just define the structure
            self._send_via_primary_sms(notification)
        except ProviderFailure:
            print(f"Primary SMS failed, switching to Backup Provider")
            self._send_via_backup_sms(notification)
        
        self._mark_sent(notification)

    def _send_via_primary_sms(self, notification):
        # actual Twilio integration
        # if fails: raise ProviderFailure("Twilio down")
        pass

    def _send_via_backup_sms(self, notification):
        # actual MessageBird integration
        # if fails: raise ProviderFailure("Backup SMS provider down")
        pass

    def _send_push(self, notification):
        # Firebase Cloud Messaging
        self._mark_sent(notification)

    def _mark_sent(self, notification):
        notification.status = NotificationStatus.SENT
        notification.save()