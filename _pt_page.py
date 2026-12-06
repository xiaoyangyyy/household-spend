import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.ine.pt/xportal/xmain?xpid=INE&xpgid=ine_indicadores&indOcorrCod=0009206&contexto=bd&selTab=tab2"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    html = resp.read().decode("utf-8", "replace")
print("html", len(html), flush=True)
Path(r"D:\555\household-spend\_probe\pt_page.html").write_text(html, encoding="utf-8")
title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
print("title", re.sub(r"\s+", " ", title.group(1)).strip()[:200] if title else "", flush=True)
for match in re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)[:4]:
    print("h1", re.sub(r"<[^>]+>", " ", re.sub(r"\s+", " ", match)).strip()[:180])
