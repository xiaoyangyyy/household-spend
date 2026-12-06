import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
print("len", len(text))
seen = set()
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    href, body = match.group(1), re.sub(r"<[^>]+>", "", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    key = (body, href)
    if key in seen:
        continue
    seen.add(key)
    low = (body + " " + href).lower()
    if any(token in low for token in ("xlsx", "xls", "csv", "vydaj", "sru", "rodin", "data", "publik", "tabul", "vdb", "otevr")):
        print(body[:100], "|", href[:160])
idx = text.lower().find("rodinn")
plain = re.sub(r"<[^>]+>", " ", text[idx:idx + 4000])
plain = re.sub(r"\s+", " ", plain)
print("---")
print(plain[:1800])
