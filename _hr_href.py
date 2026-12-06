import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\hr_home.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    body = re.sub(r"<[^>]+>", " ", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    if "Living" in body or "Income" in body or "potro" in body.lower():
        print(body[:100], "|", match.group(1)[:180])
