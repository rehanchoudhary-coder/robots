# -*- coding: utf-8 -*-
import json
import urllib.request
import ssl
from concurrent.futures import ThreadPoolExecutor

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
}

with open('data/components/components.json', 'r', encoding='utf-8') as f:
    comps = json.load(f)

def check_component(c):
    cid = c['id']
    name = c['name']
    mfr = c.get('manufacturer', '')
    url = c.get('official_portal_url') or c.get('datasheet_url')
    
    if not url or url.startswith('/'):
        return (cid, name, mfr, url, 'LOCAL_ONLY', '')
        
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=ctx, timeout=6) as resp:
            content_type = resp.headers.get('Content-Type', '')
            return (cid, name, mfr, url, str(resp.status), content_type)
    except urllib.error.HTTPError as e:
        return (cid, name, mfr, url, f'HTTP_{e.code}', '')
    except Exception as e:
        return (cid, name, mfr, url, f'ERR_{type(e).__name__}', '')

print(f"Auditing {len(comps)} components concurrently with ThreadPoolExecutor...")
with ThreadPoolExecutor(max_workers=12) as executor:
    results = list(executor.map(check_component, comps))

results.sort(key=lambda x: x[0])
for cid, name, mfr, url, status, ctype in results:
    is_pdf = 'pdf' in ctype.lower() or (url and url.lower().endswith('.pdf'))
    pdf_tag = '[PDF]' if is_pdf else '[PAGE]'
    print(f"[{status}] {pdf_tag} {cid} ({name}) -> {url}")
