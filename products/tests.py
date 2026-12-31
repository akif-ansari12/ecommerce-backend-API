from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product

User = get_user_model()


class ProductModelTest(TestCase):

    def setUp(self):
        self.seller = User.objects.create_user(
            username='seller_test',
            password='testpass123',
            role='seller'
        )

    def test_product_creation(self):
        product = Product.objects.create(
            seller=self.seller,
            name='Laptop',
            description='Test laptop',
            price=50000
        )

        self.assertEqual(product.name, 'Laptop')
        self.assertEqual(product.price, 50000)
        self.assertEqual(product.seller, self.seller)

    def test_product_belongs_to_seller(self):
        product = Product.objects.create(
            seller=self.seller,
            name='Mouse',
            description='Wireless mouse',
            price=500
        )

        self.assertEqual(product.seller.username, 'seller_test')