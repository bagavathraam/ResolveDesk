from django.conf import settings
from django.core.mail import send_mail
from django.core.mail import BadHeaderError


def send_notification_email(subject, message, recipient_email):

    if not recipient_email:
        return False

    try:
        return send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [recipient_email],
            fail_silently=False
        )

    except Exception as e:
        print(f"Email notification failed: {e}")
        return False