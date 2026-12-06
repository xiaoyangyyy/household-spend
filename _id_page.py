import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.bps.go.id/en/statistics-table/3/VTJaSFFtWklXVnBYZVdSREwyczJlbm93UWpVM1FUMDkjMw==/monthly-average-expenditure-per-capita-by-commodity-group-and-urban-rural-classification--rupiahs---2024.html?year=2024"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
dest = Path(r"D:\555\household-spend\_probe\id.html")
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
text = data.decode("utf-8", errors="replace")
for match in re.findall(r'https?://[^"\']+\.(?:xlsx|xls|csv)', text, re.I):
    print("file", match[:200])
for match in re.findall(r'href="([^"]+)"', text):
    if any(token in match.lower() for token in ("xlsx", "xls", "download", "api")):
        print("href", match[:200])
if "Food" in text or "Makanan" in text or "rupiah" in text.lower():
    print("has words")
print(text[text.lower().find("commodity"):text.lower().find("commodity") + 400] if "commodity" in text.lower() else "no commodity")
