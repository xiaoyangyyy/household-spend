import re
from pathlib import Path

def show(path, tokens):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    print("==", path, "len", len(text))
    seen = set()
    for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
        href, body = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
        body = re.sub(r"\s+", " ", body).strip()
        low = (body + " " + href).lower()
        if not any(token in low for token in tokens):
            continue
        key = (body[:90], href)
        if key in seen:
            continue
        seen.add(key)
        print(body[:110], "|", href[:190])

show(r"D:\555\household-spend\_probe\rs_hbs.html", ("xlsx", "xls", "pdf", "potroš", "budget", "expenditure", "coicop", "anket"))
print()
show(r"D:\555\household-spend\_probe\de_konsum.html", ("evs", "konsumausgabe", "wirtschaftsrechnung", "xlsx", "haushalt", "verbrauchsausgabe"))
