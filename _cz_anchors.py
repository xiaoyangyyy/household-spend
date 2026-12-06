import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_hbs.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, flags=re.I | re.S):
    href, body = match.group(1), re.sub(r"<[^>]+>", "", match.group(2))
    body = re.sub(r"\s+", " ", body).strip()
    if body and "csu.gov.cz" in href or href.startswith("/"):
        print(body[:90], "|", href[:140])
print("--- paragraph ---")
idx = text.find("Výběrová")
print(re.sub(r"<[^>]+>", " ", text[idx:idx + 2500])[:2000])
