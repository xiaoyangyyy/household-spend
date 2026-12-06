import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\it_hbs.html").read_text(encoding="utf-8", errors="replace")
print("len", len(text), "title", re.search(r"<title>(.*?)</title>", text, re.I).group(1)[:160] if re.search(r"<title>", text, re.I) else "")
seen = set()
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    href, body = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    key = (body, href)
    if key in seen:
        continue
    seen.add(key)
    low = (body + " " + href).lower()
    if any(token in low for token in ("xlsx", "xls", "csv", "pdf", "spesa", "consumo", "coicop", "household", "expenditure", "download", "dati")):
        print(body[:110], "|", href[:180])
