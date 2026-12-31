from django.test import TestCase
from django.contrib.auth import get_user_model
from accounts.models import User
from products.models import Product
from .models import Cart, CartItem

User = get_user_model()


class CartModelTest(TestCase):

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
            name='Keyboard',
            description='Mechanical keyboard',
            price=1500
        )

    def test_cart_creation(self):
        cart = Cart.objects.create(user=self.buyer)

        self.assertEqual(cart.user, self.buyer)

    def test_add_product_to_cart(self):
        cart = Cart.objects.create(user=self.buyer)

        item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=2
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(cart.item.count(), 1)