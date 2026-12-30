from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model

from .ai_categorizer import predict_category
from .models import Ticket



class AICategorizerTest(TestCase):

    # Test 1: Billing category prediction
    def test_billing_category(self):
        category = predict_category(
            "Payment failed",
            "My payment was deducted but the transaction failed."
        )

        self.assertEqual(category, "billing")

    # Test 2: Account category prediction
    def test_account_category(self):
        category = predict_category(
            "Cannot log in",
            "My account is locked and I cannot reset my password."
        )

        self.assertEqual(category, "account")

    # Test 3: Technical category prediction
    def test_technical_category(self):
        category = predict_category(
            "Application crashing",
            "The software freezes whenever I open it."
        )

        self.assertEqual(category, "technical")

    # Test 4: AI overrides customer-selected category
    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
    )
    def test_ai_overrides_customer_selected_category(self):
        User = get_user_model()

        User.objects.create_user(
            username="ai_test_customer",
            password="testpass123",
            role="customer"
        )

        self.client.login(
            username="ai_test_customer",
            password="testpass123"
        )

        self.client.post(
            "/tickets/create/",
            {
                "title": "Payment failed",
                "description": (
                    "My payment was deducted but the transaction failed."
                ),
                "priority": "high",
                "category": "general",
            }
        )

        ticket = Ticket.objects.get(
            title="Payment failed"
        )

        self.assertEqual(ticket.category, "billing")

    # Test 5: Customer can create a ticket
    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
    )
    def test_customer_can_create_ticket(self):
        User = get_user_model()

        customer = User.objects.create_user(
            username="testcustomer",
            password="testpass123",
            role="customer"
        )

        self.client.login(
            username="testcustomer",
            password="testpass123"
        )

        response = self.client.post(
            "/tickets/create/",
            {
                "title": "Payment failed",
                "description": "My payment was deducted but failed.",
                "priority": "high",
                "category": "billing",
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Ticket.objects.count(), 1)

        ticket = Ticket.objects.first()

        self.assertEqual(ticket.customer, customer)
        self.assertEqual(ticket.category, "billing")

    # Test 6: Customer cannot view another customer's ticket
    def test_customer_cannot_view_another_customers_ticket(self):
        User = get_user_model()

        customer1 = User.objects.create_user(
            username="customer_one",
            password="testpass123",
            role="customer"
        )

        User.objects.create_user(
            username="customer_two",
            password="testpass123",
            role="customer"
        )

        ticket = Ticket.objects.create(
            customer=customer1,
            title="Private customer ticket",
            description="This ticket belongs to customer one.",
            priority="low",
            category="general"
        )

        self.client.login(
            username="customer_two",
            password="testpass123"
        )

        response = self.client.get(
            f"/tickets/detail/{ticket.id}/"
        )

        self.assertEqual(response.status_code, 404)

    # Test 7: Agent can update ticket status
    def test_agent_can_update_ticket_status(self):
        User = get_user_model()

        customer = User.objects.create_user(
            username="status_customer",
            password="testpass123",
            role="customer"
        )

        agent = User.objects.create_user(
            username="status_agent",
            password="testpass123",
            role="agent"
        )

        ticket = Ticket.objects.create(
            customer=customer,
            assigned_to=agent,
            title="Status update test",
            description="Testing ticket status update.",
            priority="medium",
            category="technical",
            status="open"
        )

        self.client.login(
            username="status_agent",
            password="testpass123"
        )

        response = self.client.post(
            f"/tickets/agent-ticket/{ticket.id}/",
            {
                "status": "in_progress"
            }
        )

        ticket.refresh_from_db()

        self.assertEqual(ticket.status, "in_progress")
        self.assertEqual(response.status_code, 302)
