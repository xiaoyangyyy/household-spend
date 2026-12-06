import html
import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r'dataUrl:"([^"]+)"', text):
    url = match.group(1)
    window = text[max(0, match.start() - 400):match.start()]
    titles = re.findall(r'(?:title|nazev|label|popis):"([^"]{8,180})"', window)
    title = html.unescape(titles[-1]) if titles else ""
    print(title[:140])
    print(" ", url)
