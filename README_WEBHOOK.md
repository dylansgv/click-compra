# Configurar `.env` y probar Webhooks (pasos rápidos)

1. Copia la plantilla y rellena las credenciales locales:

```powershell
copy .env.example .env
# Edita .env y establece:
# - SECRET_KEY
# - DEBUG=True (solo en desarrollo)
# - MERCADO_PAGO_ACCESS_TOKEN
# - MERCADO_PAGO_PUBLIC_KEY
# - MERCADO_PAGO_WEBHOOK_SECRET  # valor secreto para validar firmas HMAC
```

2. Asegúrate de que `.env` está en `.gitignore` (no comitear nunca credenciales).

3. Para probar webhooks localmente con ngrok:

```powershell
ngrok http 8000
# En el dashboard de ngrok copia la URL pública (ej: https://abcd1234.ngrok.io)
# En Mercado Pago (o dashboard de pruebas) configura la URL de notificaciones:
# https://abcd1234.ngrok.io/webhook/mercado-pago/
```

4. Si usas `MERCADO_PAGO_WEBHOOK_SECRET`, la vista valida HMAC-SHA256.
   Para generar una firma de prueba (local) en PowerShell:

```powershell
$payload = '{"type":"payment","data":{"id":12345}}'
$secret = 'tu_secret_aqui'
$bytes = [System.Text.Encoding]::UTF8.GetBytes($payload)
$key = [System.Text.Encoding]::UTF8.GetBytes($secret)
$hmac = New-Object System.Security.Cryptography.HMACSHA256($key)
$sigBytes = $hmac.ComputeHash($bytes)
$sig = -join ($sigBytes | ForEach-Object { $_.ToString('x2') })
Write-Output $sig
# Usar esa firma como cabecera 'X-Hub-Signature' al POSTear el payload
```

5. Logs: la vista responde 200 para notificaciones no mapeadas y 200/403 según verificación.

---

Este archivo es una guía concisa para desarrollo local y pruebas de webhooks con Mercado Pago.
