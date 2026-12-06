import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\at_konsum.html").read_text(encoding="utf-8", errors="replace")
print("title", re.search(r"<title>(.*?)</title>", text, re.I).group(1)[:180])
seen = set()
for match in re.finditer(r'href="([^"]+)"', text, flags=re.I):
    href = match.group(1)
    low = href.lower()
    if any(token in low for token in ("xlsx", "xls", "csv", "ods", "px", "download", "konsum", "coicop", "opendata", "statcube")):
        if href not in seen:
            seen.add(href)
            print(href[:220])
print("--- text ---")
plain = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
plain = re.sub(r"<[^>]+>", "\n", plain)
lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
for line in lines:
    if len(line) > 50 and any(token in line.lower() for token in ("euro", "coicop", "food", "nahrung", "expenditure", "konsum")):
        print(line[:200])
