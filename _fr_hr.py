import re
from pathlib import Path

def links(path, tokens):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    title = re.search(r"<title>(.*?)</title>", text, re.I)
    print("==", path, title.group(1)[:120] if title else "")
    seen = set()
    for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
        href, body = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
        body = re.sub(r"\s+", " ", body).strip()
        key = (body[:100], href)
        if key in seen or not body:
            continue
        seen.add(key)
        low = (body + " " + href).lower()
        if any(token in low for token in tokens):
            print(body[:120], "|", href[:170])

links(r"D:\555\household-spend\_probe\fr_search.html", ("budget", "famille", "consommation", "dépense", "depense", "xlsx"))
print()
links(r"D:\555\household-spend\_probe\hr_home.html", ("potroš", "potros", "kućan", "kucan", "expenditure", "household", "coicop", "trošak", "trosak"))
