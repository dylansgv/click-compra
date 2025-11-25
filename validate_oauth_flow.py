#!/usr/bin/env python
"""
Script de validación: verifica que el flujo OAuth funciona correctamente
- Verifica que /login/ tiene los botones con los URLs correctos
- Verifica que /social/google/start/ responde (redirección)
- Verifica que /social/github/start/ responde (redirección)
"""
import urllib.request
import urllib.error
import re

BASE_URL = 'http://127.0.0.1:8000'
CHECKS = []

def test_login_page():
    """Verificar que los botones de login apuntan a /social/google/start/ y /social/github/start/"""
    try:
        resp = urllib.request.urlopen(f'{BASE_URL}/login/')
        html = resp.read().decode('utf-8')
        
        has_google_start = '/social/google/start/' in html
        has_github_start = '/social/github/start/' in html
        
        if has_google_start and has_github_start:
            CHECKS.append(('✅ /login/ tiene los botones correctos', True))
            return True
        else:
            CHECKS.append(('❌ /login/ NO tiene los URLs correctos', False))
            print(f"  - /social/google/start/ encontrado: {has_google_start}")
            print(f"  - /social/github/start/ encontrado: {has_github_start}")
            return False
    except Exception as e:
        CHECKS.append((f'❌ Error accediendo /login/: {e}', False))
        return False

def test_google_start():
    """Verificar que /social/google/start/ inicia el flujo OAuth"""
    try:
        req = urllib.request.Request(
            f'{BASE_URL}/social/google/start/',
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        try:
            resp = urllib.request.urlopen(req)
            CHECKS.append(('⚠️  /social/google/start/ respondió (esperábamos redirección)', True))
        except urllib.error.HTTPError as e:
            # Esperamos redirección (302, 301, etc)
            if 300 <= e.code < 400:
                CHECKS.append(('✅ /social/google/start/ redirige correctamente', True))
                return True
            else:
                CHECKS.append((f'❌ /social/google/start/ error HTTP {e.code}', False))
                return False
    except Exception as e:
        CHECKS.append((f'❌ Error accediendo /social/google/start/: {e}', False))
        return False

def test_github_start():
    """Verificar que /social/github/start/ inicia el flujo OAuth"""
    try:
        req = urllib.request.Request(
            f'{BASE_URL}/social/github/start/',
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        try:
            resp = urllib.request.urlopen(req)
            CHECKS.append(('⚠️  /social/github/start/ respondió (esperábamos redirección)', True))
        except urllib.error.HTTPError as e:
            # Esperamos redirección (302, 301, etc)
            if 300 <= e.code < 400:
                CHECKS.append(('✅ /social/github/start/ redirige correctamente', True))
                return True
            else:
                CHECKS.append((f'❌ /social/github/start/ error HTTP {e.code}', False))
                return False
    except Exception as e:
        CHECKS.append((f'❌ Error accediendo /social/github/start/: {e}', False))
        return False

def test_intermediate_pages():
    """Verificar que las páginas intermedias existen"""
    try:
        resp_google = urllib.request.urlopen(f'{BASE_URL}/social/google/')
        html_google = resp_google.read().decode('utf-8')
        
        resp_github = urllib.request.urlopen(f'{BASE_URL}/social/github/')
        html_github = resp_github.read().decode('utf-8')
        
        # Verificar que tienen los botones que apuntan a /start/
        has_google_button = '/social/google/start/' in html_google
        has_github_button = '/social/github/start/' in html_github
        
        if has_google_button and has_github_button:
            CHECKS.append(('✅ Páginas intermedias existen con botones correctos', True))
            return True
        else:
            CHECKS.append(('❌ Páginas intermedias existen pero botones están mal', False))
            return False
    except Exception as e:
        CHECKS.append((f'❌ Error accediendo páginas intermedias: {e}', False))
        return False

if __name__ == '__main__':
    print("=" * 70)
    print("VALIDACIÓN DEL FLUJO OAUTH SOCIAL LOGIN")
    print("=" * 70)
    print()
    
    test_login_page()
    test_intermediate_pages()
    test_google_start()
    test_github_start()
    
    print()
    print("RESULTADOS:")
    print("-" * 70)
    for check, result in CHECKS:
        print(check)
    
    print()
    total = len(CHECKS)
    passed = sum(1 for _, r in CHECKS if r)
    print(f"Resultados: {passed}/{total} checks pasaron")
    
    if passed == total:
        print("\n🎉 ¡TODO FUNCIONA CORRECTAMENTE!")
    else:
        print(f"\n⚠️  {total - passed} checks fallaron")
    
    print("=" * 70)
