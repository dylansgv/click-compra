#!/usr/bin/env python
import requests

print("Probando Google OAuth login endpoint...")
r = requests.get('http://127.0.0.1:8000/accounts/google/login/', allow_redirects=False)
print(f"Status code: {r.status_code}")

if r.status_code in [301, 302]:
    location = r.headers.get('Location', '')
    print(f"✅ Redirección a: {location[:80]}...")
    print("✅ Google login endpoint funcionando!" if 'accounts.google.com' in location or 'google' in location.lower() else "⚠️ Redirección inesperada")
else:
    print(f"Body length: {len(r.text)}")
    if 'DoesNotExist' in r.text or 'Exception' in r.text:
        print("❌ Aún hay error")
    else:
        print("✅ Página cargó sin error")

print("\n" + "="*60)
print("Probando GitHub OAuth login endpoint...")
r2 = requests.get('http://127.0.0.1:8000/accounts/github/login/', allow_redirects=False)
print(f"Status code: {r2.status_code}")

if r2.status_code in [301, 302]:
    location = r2.headers.get('Location', '')
    print(f"✅ Redirección a: {location[:80]}...")
    print("✅ GitHub login endpoint funcionando!" if 'github' in location.lower() else "⚠️ Redirección inesperada")
else:
    print(f"Body length: {len(r2.text)}")
    if 'DoesNotExist' in r2.text:
        print("❌ Aún hay error")
    else:
        print("✅ Página cargó sin error")
