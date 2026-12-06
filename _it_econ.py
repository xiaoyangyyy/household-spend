import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\it_econ.html").read_text(encoding="utf-8", errors="replace")
print("title", re.search(r"<title>(.*?)</title>", text, re.I).group(1)[:180])
seen = set()
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    href, body = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    key = (body[:80], href)
    if key in seen or not body:
        continue
    seen.add(key)
    low = (body + " " + href).lower()
    if any(token in low for token in ("spes", "consum", "expend", "coicop", "xlsx", "csv", "esploradati", "databrowser", "household")):
        print(body[:120], "|", href[:170])
