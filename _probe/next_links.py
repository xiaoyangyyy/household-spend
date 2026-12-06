# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
URLS = {
    "bw": "https://www.statsbots.org.bw/",
    "zm": "https://www.zamstats.gov.zm/",
    "ls": "https://www.bos.gov.ls/",
    "ng": "https://www.nigerianstat.gov.ng/",
    "fj": "https://www.statsfiji.gov.fj/",
    "ws": "https://www.sbs.gov.ws/",
    "pg": "https://www.nso.gov.pg/",
    "dz": "https://www.ons.dz/",
}
NEEDLE = re.compile(r"household|expenditure|hies|hbs|budget|living|income|survey|poverty|consumption", re.I)
for key, url in URLS.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=30) as resp:
            raw = resp.read(2000000)
            final = resp.geturl()
        (OUT / f"{key}_home.html").write_bytes(raw)
        text = raw.decode("utf-8", "replace")
        print("OK", key, final, len(raw), flush=True)
        for match in re.finditer(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", text, re.I | re.S):
            href, inner = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
            inner = re.sub(r"\s+", " ", inner).strip()
            if NEEDLE.search(href) or NEEDLE.search(inner):
                if href.startswith("data:"):
                    continue
                print(" ", inner[:80], "|", href[:160], flush=True)
    except Exception as exc:
        print("FAIL", key, type(exc).__name__, str(exc)[:120], flush=True)
