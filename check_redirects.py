#!/usr/bin/env python
"""Verificar los códigos de respuesta y headers de redirección"""
import urllib.request
import urllib.error

BASE_URL = 'http://127.0.0.1:8000'

def check_redirect(url):
    """Verificar si la URL redirige y mostrar detalles"""
    print(f"\nVerificando: {url}")
    print("-" * 60)
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    # No seguir redirecciones automáticas
    opener = urllib.request.build_opener(urllib.request.HTTPErrorProcessor())
    
    try:
        resp = opener.open(req)
        print(f"✅ Código: {resp.code}")
        print(f"   Headers: {dict(resp.headers)}")
    except urllib.error.HTTPError as e:
        print(f"   Código: {e.code}")
        print(f"   Headers:")
        for key, value in e.headers.items():
            print(f"     - {key}: {value}")
        
        if 'Location' in e.headers:
            print(f"\n   ➜ Redirige a: {e.headers['Location']}")

check_redirect(f'{BASE_URL}/social/google/start/')
check_redirect(f'{BASE_URL}/social/github/start/')
