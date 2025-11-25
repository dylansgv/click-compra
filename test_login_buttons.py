import requests
r = requests.get('http://127.0.0.1:8000/login/')
print('status', r.status_code)
text = r.text
print('google button present:', '/accounts/google/login/' in text)
print('github button present:', '/accounts/github/login/' in text)
