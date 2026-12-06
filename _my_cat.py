import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\my_hies_cat.html").read_text(encoding="utf-8", errors="replace")
print("len", len(text))
for word in ("hies", "csv", "parquet", "api", "expenditure", "COICOP", "food"):
    print(word, text.lower().count(word.lower()))
print("--- urls")
seen = set()
for match in re.finditer(r"https?://[^\"'\\ ]{10,160}", text):
    url = match.group(0)
    if any(bit in url.lower() for bit in ("api", "hies", "csv", "parquet", "catalogue", "data.gov")):
        if url not in seen:
            seen.add(url)
            print(url[:200])
