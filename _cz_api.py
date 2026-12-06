import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
for token in ("api/", "katalog", "30847", ".json", "product"):
    print(token, text.lower().count(token.lower()))
urls = set(re.findall(r"https?://[^\"'\\ ]+", text))
for url in sorted(urls):
    if any(part in url.lower() for part in ("api", "katalog", "vdb", "data.", "produkt")):
        print(url[:220])
