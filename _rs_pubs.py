import html
import json
import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\rs_budget.html").read_text(encoding="utf-8", errors="replace")
match = re.search(r'source="(\{.*?\})"', text)
print("json", bool(match), "len", len(match.group(1)) if match else 0)
if not match:
    raise SystemExit
raw = html.unescape(match.group(1))
data = json.loads(raw)
pubs = data["Publications"]
print("pubs", len(pubs))
for pub in pubs:
    title = pub.get("Title")
    if "budget" not in title.lower() and "potro" not in title.lower():
        continue
    files = pub.get("Files") or []
    print(pub.get("ReferenceYear"), title)
    for item in files:
        print(" ", item.get("Location") or item.get("Url") or list(item)[:8])
