from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserModelTest(TestCase):

    def test_buyer_creation(self):
        user = User.objects.create_user(
            username='buyer_test',
            password='testpass123',
            role='buyer'
        )
        self.assertEqual(user.role, 'buyer')
        self.assertTrue(user.check_password('testpass123'))

    def test_seller_creation(self):
        user = User.objects.create_user(
            username='seller_test',
            password='testpass123',
            role='seller'
        )
        self.assertEqual(user.role, 'seller')