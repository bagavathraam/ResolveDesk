from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Ticket, TicketStatusHistory


class TicketSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source='customer.username',
        read_only=True
    )

    assigned_agent_name = serializers.CharField(
        source='assigned_to.username',
        read_only=True
    )

    class Meta:
        model = Ticket

        fields = [
            'id',
            'title',
            'description',
            'category',
            'priority',
            'status',
            'customer',
            'customer_name',
            'assigned_to',
            'assigned_agent_name',
            'sla_deadline',
            'sla_breached',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'customer',
            'assigned_to',
            'sla_deadline',
            'sla_breached',
            'created_at',
            'updated_at',
        ]

    # Calculate SLA deadline
    def calculate_sla_deadline(self, priority):

        sla_hours = {
            'urgent': 2,
            'high': 6,
            'medium': 24,
            'low': 48,
        }

        return timezone.now() + timedelta(
            hours=sla_hours[priority]
        )

    # Create ticket
    def create(self, validated_data):
        
        priority = validated_data.get('priority', 'medium')
        
        # Every new ticket must start as open
        validated_data['status'] = 'open'
        validated_data['sla_deadline'] = (
        self.calculate_sla_deadline(priority)
        )
        return super().create(validated_data)

    # Update ticket
    def update(self, instance, validated_data):

        old_status = instance.status
        new_status = validated_data.get(
            'status',
            old_status
        )

        old_priority = instance.priority
        new_priority = validated_data.get(
            'priority',
            old_priority
        )

        # Recalculate SLA when priority changes
        if new_priority != old_priority:

            instance.sla_deadline = (
                self.calculate_sla_deadline(new_priority)
            )

            instance.sla_breached = False
            instance.sla_reminder_sent = False
            instance.sla_breach_email_sent = False

        # Save ticket changes
        updated_ticket = super().update(
            instance,
            validated_data
        )

        # Record status history
        if new_status != old_status:

            request = self.context.get('request')

            TicketStatusHistory.objects.create(
                ticket=updated_ticket,
                old_status=old_status,
                new_status=new_status,
                changed_by=(
                    request.user if request else None
                )
            )

        return updated_ticket


from .models import TicketComment


class TicketCommentSerializer(serializers.ModelSerializer):

    sender_name = serializers.CharField(
        source='sender.username',
        read_only=True
    )

    class Meta:
        model = TicketComment

        fields = [
            'id',
            'ticket',
            'sender',
            'sender_name',
            'message',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'ticket',
            'sender',
            'sender_name',
            'created_at',
        ]

class TicketStatusHistorySerializer(serializers.ModelSerializer):

    changed_by_name = serializers.CharField(
        source='changed_by.username',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = TicketStatusHistory

        fields = [
            'id',
            'ticket',
            'old_status',
            'new_status',
            'changed_by',
            'changed_by_name',
            'changed_at',
        ]

        read_only_fields = fields