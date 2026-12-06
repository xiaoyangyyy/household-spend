import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\my_open.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r"https?://[^\"'\\ ]{8,120}", text):
    url = match.group(0)
    if any(bit in url.lower() for bit in ("api", "catalogue", "data", "hies")):
        print(url[:180])
print("--- scripts")
for match in re.finditer(r'src="([^"]+)"', text):
    print(match.group(1)[:180])
