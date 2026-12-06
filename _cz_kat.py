import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
idx = text.find('id="katalog-produktu"')
if idx < 0:
    idx = text.find("katalog-produktu")
print("idx", idx)
chunk = text[idx:idx + 12000]
plain = re.sub(r"<script[\s\S]*?</script>", " ", chunk, flags=re.I)
plain = re.sub(r"<[^>]+>", "\n", plain)
lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
for line in lines:
    if line and not line.startswith("document.") and "function " not in line:
        print(line[:200])
print("--- href ---")
for href in re.findall(r'href="([^"]+)"', chunk):
    if href.startswith("#"):
        continue
    print(href[:220])
