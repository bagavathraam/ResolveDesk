from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from tickets.models import Ticket
from tickets.email_utils import send_notification_email


class Command(BaseCommand):

    help = 'Send automated SLA reminder and breach emails'

    def handle(self, *args, **kwargs):

        now = timezone.now()

        active_tickets = Ticket.objects.exclude(
            status__in=['resolved', 'closed']
        ).select_related('assigned_to')

        # 1. SLA approaching deadline
        approaching_tickets = active_tickets.filter(
            sla_deadline__gt=now,
            sla_deadline__lte=now + timedelta(hours=2),
            sla_reminder_sent=False
        )

        for ticket in approaching_tickets:

            if not ticket.assigned_to or not ticket.assigned_to.email:
                continue

            sent = send_notification_email(
                subject='SLA Deadline Approaching',
                message=f'Hello {ticket.assigned_to.username},\n\n'
                        f'Ticket #{ticket.id} is approaching its SLA deadline.\n'
                        f'Title: {ticket.title}\n'
                        f'Deadline: {ticket.sla_deadline}\n\n'
                        f'Please resolve this ticket before the deadline.',
                recipient_email=ticket.assigned_to.email
            )

            if sent:
                ticket.sla_reminder_sent = True
                ticket.save(update_fields=['sla_reminder_sent'])

        # 2. SLA breached
        breached_tickets = active_tickets.filter(
            sla_deadline__lt=now,
            sla_breach_email_sent=False
        )

        for ticket in breached_tickets:

            if not ticket.assigned_to or not ticket.assigned_to.email:
                continue

            sent = send_notification_email(
                subject='SLA Deadline Breached',
                message=f'Hello {ticket.assigned_to.username},\n\n'
                        f'The SLA deadline for ticket #{ticket.id} has been breached.\n'
                        f'Title: {ticket.title}\n\n'
                        f'Please take immediate action.',
                recipient_email=ticket.assigned_to.email
            )

            if sent:
                ticket.sla_breached = True
                ticket.sla_breach_email_sent = True
                ticket.save(update_fields=[
                    'sla_breached',
                    'sla_breach_email_sent'
                ])

        self.stdout.write(
            self.style.SUCCESS('SLA notification check completed.')
        )