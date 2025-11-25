from django.test import TestCase, Client
from django.urls import reverse
from click_compra.users.models import User
from .models import Product, Category, Cart, CartItem, Order, OrderItem
from unittest.mock import patch, MagicMock
import json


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


class CartTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.buyer = User.objects.create_user(username='buyer1', email='buyer@example.com', password='pass', role='buyer')
        self.seller = User.objects.create_user(username='seller1', email='seller@example.com', password='pass', role='seller')
        self.cat = Category.objects.create(nombre='TestCat')
        self.product = Product.objects.create(
            vendedor=self.seller,
            categoria=self.cat,
            nombre='Test Product',
            descripcion='Desc',
            precio='50.00',
            stock=10,
            foto='products/test.jpg'
        )

    def test_buyer_can_add_to_cart(self):
        self.client.login(username='buyer1', password='pass')
        url = reverse('add_to_cart', args=[self.product.id])
        resp = self.client.post(url, {'quantity': 2}, follow=True)
        self.assertEqual(resp.status_code, 200)
        cart = Cart.objects.get(buyer=self.buyer)
        self.assertEqual(cart.items.count(), 1)
        item = cart.items.first()
        self.assertEqual(item.quantity, 2)

    def test_cart_get_total(self):
        cart = Cart.objects.create(buyer=self.buyer)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)
        total = cart.get_total()
        self.assertEqual(total, 100.00)  # 50.00 * 2

    def test_buyer_can_remove_from_cart(self):
        self.client.login(username='buyer1', password='pass')
        cart = Cart.objects.create(buyer=self.buyer)
        item = CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        url = reverse('remove_from_cart', args=[item.id])
        resp = self.client.post(url, follow=True)
        self.assertEqual(resp.status_code, 200)
        with self.assertRaises(CartItem.DoesNotExist):
            CartItem.objects.get(id=item.id)


class CheckoutTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.buyer = User.objects.create_user(username='buyer1', email='buyer@example.com', password='pass', role='buyer')
        self.seller = User.objects.create_user(username='seller1', email='seller@example.com', password='pass', role='seller')
        self.cat = Category.objects.create(nombre='TestCat')
        self.product = Product.objects.create(
            vendedor=self.seller,
            categoria=self.cat,
            nombre='Test Product',
            descripcion='Desc',
            precio='100.00',
            stock=5,
            foto='products/test.jpg'
        )
        self.cart = Cart.objects.create(buyer=self.buyer)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=1)

    @patch('mercadopago.SDK')
    def test_checkout_creates_order_and_preference(self, mock_sdk):
        """Test checkout flow creates Order and calls Mercado Pago SDK"""
        # Mock mercadopago.SDK response
        mock_instance = MagicMock()
        mock_sdk.return_value = mock_instance
        mock_preference_create = MagicMock()
        mock_preference_create.return_value = {
            'response': {
                'id': 'test-preference-id-123',
                'init_point': 'https://www.mercadopago.com/checkout/test'
            }
        }
        mock_instance.preference.return_value.create = mock_preference_create

        self.client.login(username='buyer1', password='pass')
        url = reverse('checkout')
        resp = self.client.post(url, follow=True)

        # Check Order was created
        order = Order.objects.filter(buyer=self.buyer).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.total_price, 100.00)
        self.assertEqual(order.status, 'pending')

        # Check OrderItem was created
        order_item = OrderItem.objects.filter(order=order).first()
        self.assertIsNotNone(order_item)
        self.assertEqual(order_item.quantity, 1)
        self.assertEqual(order_item.price, 100.00)

        # Check preference was created
        mock_preference_create.assert_called_once()
        call_args = mock_preference_create.call_args[0][0]
        self.assertEqual(len(call_args['items']), 1)
        self.assertEqual(call_args['items'][0]['unit_price'], 100.00)

    def test_checkout_with_empty_cart_fails(self):
        self.client.login(username='buyer1', password='pass')
        self.cart.items.all().delete()
        url = reverse('checkout')
        resp = self.client.post(url, follow=True)
        # Should get warning and redirect back to view_cart
        self.assertEqual(resp.status_code, 200)
