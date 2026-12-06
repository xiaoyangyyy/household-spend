import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_hbs.html").read_text(encoding="utf-8", errors="replace")
print("len", len(text))
hrefs = re.findall(r'href="([^"]+)"', text)
keep = []
for href in hrefs:
    low = href.lower()
    if any(token in low for token in ("xlsx", "xls", "csv", "vydaj", "spotreb", "domac", "hbs", "coicop", "vdb")):
        keep.append(href)
print("kept", len(keep))
for href in keep[:80]:
    print(href[:180])
print("--- titles ---")
titles = re.findall(r"<h[1-3][^>]*>(.*?)</h[1-3]>", text, flags=re.I)
for title in titles[:20]:
    print(re.sub("<[^>]+>", "", title)[:120])
