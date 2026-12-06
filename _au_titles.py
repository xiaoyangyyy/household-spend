import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\au.html").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
for name in ("65300do001", "65300do005", "65300do011", "65300DO011", "65300do013"):
    pos = text.lower().find(name.lower())
    print("---", name, pos)
    if pos >= 0:
        print(text[max(0, pos - 180):pos + 80])
