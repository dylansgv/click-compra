import urllib.request, sys, re

if len(sys.argv) < 2:
    print('Usage: fetch_links.py <url>')
    sys.exit(1)

url = sys.argv[1]
resp = urllib.request.urlopen(url)
html = resp.read().decode('utf-8')
for m in re.finditer(r'href="([^"]+)"', html):
    print(m.group(1))
