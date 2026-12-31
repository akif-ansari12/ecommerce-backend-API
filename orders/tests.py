from django.test import TestCase
from django.contrib.auth import get_user_model
from products.models import Product
from .models import Order, OrderItem

User = get_user_model()


class OrderModelTest(TestCase):

    def setUp(self):
        self.buyer = User.objects.create_user(
            username='buyer_test',
            password='testpass123',
            role='buyer'
        )

        self.seller = User.objects.create_user(
            username='seller_test',
            password='testpass123',
            role='seller'
        )

        self.product = Product.objects.create(
            seller=self.seller,
            name='Laptop',
            description='Test laptop',
            price=50000
        )

    def test_order_creation(self):
        order = Order.objects.create(
            user=self.buyer,
            total_price=50000,
            status='confirmed'
        )

        self.assertEqual(order.user, self.buyer)
        self.assertEqual(order.total_price, 50000)

    def test_order_item_creation(self):
        order = Order.objects.create(
            user=self.buyer,
            total_price=100000
        )

        item = OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=2,
            price=50000
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(order.items.count(), 1)

    def test_order_cancellation(self):
        order = Order.objects.create(
            user=self.buyer,
            total_price=50000
        )

        order.status = 'cancelled'
        order.save()

        order.refresh_from_db()

        self.assertEqual(order.status, 'cancelled')