import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_embed.html").read_text(encoding="utf-8", errors="replace")
print("scripts", len(re.findall(r"<script", text, flags=re.I)))
for match in re.finditer(r"<script[^>]*>([\s\S]*?)</script>", text, flags=re.I):
    body = match.group(1).strip()
    if body:
        print("---")
        print(body[:1500])
print("len", len(text))
