import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\au.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r'aria-label="(Download - [^"]+)"', text):
    print(match.group(1)[:160])
