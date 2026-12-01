import os
import json

base_dir = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots"
comp_file = os.path.join(base_dir, "data", "components", "components.json")

with open(comp_file, "r", encoding="utf-8") as f:
    comps = json.load(f)

print(f"Total Components: {len(comps)}")
print("-" * 100)
for idx, c in enumerate(comps, 1):
    cid = c.get("id")
    name = c.get("name")
    mfr = c.get("manufacturer", "MISSING")
    part = c.get("part_number", "MISSING")
    url = c.get("datasheet_url", "MISSING")
    print(f"{idx:02d}. ID: {cid:20} | MFR: {mfr:22} | Part: {part:20} | URL: {url}")
