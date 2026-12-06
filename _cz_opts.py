import html
import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_embed.html").read_text(encoding="utf-8", errors="replace")
match = re.search(r'data-opts="([^"]+)"', text)
opts = html.unescape(match.group(1))
print(opts[:4000])
print("--- urls ---")
for found in re.findall(r"https?://[^\"'\\ ]+|/[a-zA-Z0-9_./?-]{8,}", opts):
    print(found[:200])
