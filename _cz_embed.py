import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_embed.html").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
plain = re.sub(r"<[^>]+>", "\n", plain)
lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
for line in lines:
    if line and len(line) > 8:
        print(line[:180])
print("--- links ---")
for href in re.findall(r'href="([^"]+)"', text):
    if "pvo" in href or "vystup" in href or "tabul" in href.lower():
        print(href[:240])
