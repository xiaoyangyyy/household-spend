import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
for token in ("xlsx", "xls", "csv", "pdf", "katalog", "30847", "data-a-casove"):
    print(token, text.lower().count(token.lower()))
idx = text.find("data-a-casove-rady")
print("idx", idx)
chunk = text[idx:idx + 6000]
plain = re.sub(r"<script[\s\S]*?</script>", " ", chunk, flags=re.I)
plain = re.sub(r"<[^>]+>", "\n", plain)
lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
for line in lines:
    if line:
        print(line[:180])
print("--- hrefs in chunk ---")
for href in re.findall(r'href="([^"]+)"', chunk):
    print(href[:200])
