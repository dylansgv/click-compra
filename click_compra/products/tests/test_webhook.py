from django.test import TestCase, override_settings, Client
from django.urls import reverse
import hmac
import hashlib

class MercadoPagoWebhookTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('mercado_pago_webhook')
        self.secret = 'testsecret123'
        self.payload = b'{"type":"other","data":{}}'

    @override_settings(MERCADO_PAGO_WEBHOOK_SECRET='testsecret123')
    def test_webhook_rejects_bad_signature(self):
        # Send request with incorrect signature
        bad_sig = 'bad_signature'
        resp = self.client.post(self.url, data=self.payload, content_type='application/json', **{'HTTP_X_HUB_SIGNATURE': bad_sig})
        self.assertEqual(resp.status_code, 403)

    @override_settings(MERCADO_PAGO_WEBHOOK_SECRET='testsecret123')
    def test_webhook_accepts_valid_signature(self):
        # Compute HMAC-SHA256 signature
        sig = hmac.new(self.secret.encode('utf-8'), self.payload, hashlib.sha256).hexdigest()
        resp = self.client.post(self.url, data=self.payload, content_type='application/json', **{'HTTP_X_HUB_SIGNATURE': sig})
        # The view returns 200 for non-payment topics after verification
        self.assertEqual(resp.status_code, 200)
