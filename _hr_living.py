import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\hr_living.html").read_text(encoding="utf-8", errors="replace")
print("title", re.search(r"<title>(.*?)</title>", text, re.I).group(1)[:160])
seen = set()
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    href, body = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    key = (body[:110], href)
    if key in seen or not body:
        continue
    seen.add(key)
    low = (body + " " + href).lower()
    if any(token in low for token in ("expend", "consum", "household", "budget", "potro", "xlsx", "xls", "csv", "coicop", "food")):
        print(body[:130], "|", href[:190])
