from django.test import TestCase
from django.contrib.auth import get_user_model
from orders.models import Order
from .models import Payment

User = get_user_model()


class PaymentModelTest(TestCase):

    def setUp(self):
        self.buyer = User.objects.create_user(
            username='payment_buyer',
            password='testpass123',
            role='buyer'
        )

        self.order = Order.objects.create(
            user=self.buyer,
            total_price=2500,
            status='confirmed'
        )

    def test_payment_creation(self):
        payment = Payment.objects.create(
            order=self.order,
            amount=2500,
            payment_method='cod',
            status='pending'
        )

        self.assertEqual(payment.amount, 2500)
        self.assertEqual(payment.status, 'pending')
        self.assertEqual(payment.order, self.order)

    def test_payment_success(self):
        payment = Payment.objects.create(
            order=self.order,
            amount=2500,
            payment_method='razorpay',
            status='pending'
        )

        payment.status = 'success'
        payment.transaction_id = 'TEST123'
        payment.save()

        payment.refresh_from_db()

        self.assertEqual(payment.status, 'success')
        self.assertEqual(payment.transaction_id, 'TEST123')