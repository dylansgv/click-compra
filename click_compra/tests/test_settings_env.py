import importlib
import click_compra.settings as settings
import unittest

class SettingsEnvTest(unittest.TestCase):
    def test_mercado_pago_env_usage_in_settings_file(self):
        # Leer el archivo fuente de settings.py y comprobar que usa os.getenv para las credenciales
        try:
            settings_path = settings.__file__
        except Exception:
            self.fail('No se pudo localizar click_compra.settings')

        with open(settings_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Asegurarnos de que la configuración lee desde os.getenv
        self.assertIn('MERCADO_PAGO_ACCESS_TOKEN = os.getenv', content, 'settings.py debe usar os.getenv para MERCADO_PAGO_ACCESS_TOKEN')
        self.assertIn('MERCADO_PAGO_PUBLIC_KEY = os.getenv', content, 'settings.py debe usar os.getenv para MERCADO_PAGO_PUBLIC_KEY')

if __name__ == '__main__':
    unittest.main()
