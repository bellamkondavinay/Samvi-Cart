from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Product
class StoreSmokeTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Books", slug="books")
        Product.objects.create(name="Python Book", slug="python-book", category=category, price="20.00", stock=5)
    def test_catalog_loads(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Book")
    def test_checkout_requires_login(self):
        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 302)
