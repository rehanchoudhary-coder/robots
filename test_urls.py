import json
import os
import urllib.request
import urllib.error
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

base_dir = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots"
comp_file = os.path.join(base_dir, "data", "components", "components.json")

with open(comp_file, "r", encoding="utf-8") as f:
    comps = json.load(f)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

results = []
for idx, c in enumerate(comps, 1):
    cid = c["id"]
    url = c.get("datasheet_url", "")
    status_str = "NO_URL"
    content_type = ""
    if url:
        try:
            req = urllib.request.Request(url, headers=headers, method="HEAD")
            with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
                status_str = f"HTTP {resp.status}"
                content_type = resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            # Try GET if HEAD is not allowed
            try:
                req = urllib.request.Request(url, headers=headers, method="GET")
                with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
                    status_str = f"HTTP {resp.status} (GET)"
                    content_type = resp.headers.get("Content-Type", "")
            except urllib.error.HTTPError as e2:
                status_str = f"ERR {e2.code}"
            except Exception as e2:
                status_str = f"ERR {type(e2).__name__}"
        except Exception as e:
            # Try GET
            try:
                req = urllib.request.Request(url, headers=headers, method="GET")
                with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
                    status_str = f"HTTP {resp.status} (GET)"
                    content_type = resp.headers.get("Content-Type", "")
            except Exception as e2:
                status_str = f"ERR {type(e2).__name__}"

    is_pdf = "pdf" in content_type.lower() or url.lower().endswith(".pdf")
    results.append({
        "id": cid,
        "name": c["name"],
        "url": url,
        "status": status_str,
        "content_type": content_type,
        "is_pdf": is_pdf
    })
    print(f"{idx:02d}. {cid:20} -> {status_str:15} | PDF={is_pdf} | {url[:60]}")

with open(os.path.join(base_dir, "url_audit_results.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
