import html
import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
seen = set()
for match in re.finditer(r'dataUrl:"(/datastat/api/dotaz/data/vybery/uzivatelske/[^"]+)"', text):
    url = match.group(1)
    if url in seen:
        continue
    seen.add(url)
    window = html.unescape(text[max(0, match.start() - 700):match.start()])
    window = re.sub(r"\s+", " ", window)
    print(window[-500:])
    print("URL", url)
    print("====")
