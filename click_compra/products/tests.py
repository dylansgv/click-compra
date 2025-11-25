from django.test import TestCase, Client
from django.urls import reverse
from click_compra.users.models import User
from .models import Product, Category


class ProductEditDeleteTests(TestCase):
    def setUp(self):
        self.client = Client()
        # create users
        self.seller = User.objects.create_user(username='seller1', email='seller@example.com', password='pass', role='seller')
        self.other = User.objects.create_user(username='buyer1', email='buyer@example.com', password='pass', role='buyer')
        # category
        self.cat = Category.objects.create(nombre='TestCat')
        # product
        self.product = Product.objects.create(
            vendedor=self.seller,
            categoria=self.cat,
            nombre='Producto Test',
            descripcion='Desc',
            precio='10.00',
            stock=5,
            foto='products/test.jpg'
        )

    def test_seller_can_edit_product(self):
        self.client.login(username='seller1', password='pass')
        url = reverse('edit_product', args=[self.product.id])
        resp = self.client.post(url, {
            'categoria': self.cat.id,
            'nombre': 'Producto Mod',
            'descripcion': 'Desc mod',
            'precio': '12.00',
            'stock': 3,
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.nombre, 'Producto Mod')

    def test_other_cannot_edit_product(self):
        self.client.login(username='buyer1', password='pass')
        url = reverse('edit_product', args=[self.product.id])
        resp = self.client.post(url, {
            'categoria': self.cat.id,
            'nombre': 'Hacker Mod',
            'descripcion': 'Bad',
            'precio': '1.00',
            'stock': 1,
        })
        # view uses get_object_or_404 with vendedor=request.user -> should be 404
        self.assertEqual(resp.status_code, 404)

    def test_seller_can_delete_product(self):
        self.client.login(username='seller1', password='pass')
        url = reverse('delete_product', args=[self.product.id])
        resp = self.client.post(url, follow=True)
        self.assertEqual(resp.status_code, 200)
        with self.assertRaises(Product.DoesNotExist):
            Product.objects.get(id=self.product.id)
