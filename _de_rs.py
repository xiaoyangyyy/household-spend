import re
from pathlib import Path

def show(path, tokens):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    title = re.search(r"<title>(.*?)</title>", text, re.I)
    print("==", title.group(1)[:140] if title else path)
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
            print(body[:120], "|", href[:180])

show(r"D:\555\household-spend\_probe\de_home.html", ("konsum", "verbrauch", "haushalt", "evs", "einnahmen"))
print()
show(r"D:\555\household-spend\_probe\rs_home.html", ("potroš", "potros", "household", "expenditure", "consumption", "budget", "domać"))
