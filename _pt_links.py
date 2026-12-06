import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\pt_home.html").read_text(encoding="utf-8", errors="replace")
print("title", re.search(r"<title>(.*?)</title>", text, re.I).group(1)[:160] if re.search(r"<title>", text, re.I) else "")
seen = set()
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    href, body = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    key = (body[:100], href)
    if key in seen or not body:
        continue
    seen.add(key)
    low = (body + " " + href).lower()
    if any(token in low for token in ("despes", "orçament", "orcament", "consumo", "famíl", "famil", "idef", "coicop")):
        print(body[:130], "|", href[:190])
