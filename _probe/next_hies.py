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
    "ws_hies": "https://www.sbs.gov.ws/hies/",
    "pg_hies": "https://www.nso.gov.pg/census-surveys/household-and-income-expenditure-survey/",
    "bw_survey": "https://www.statsbots.org.bw/census-and-survey",
}
for key, url in URLS.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=30) as resp:
            raw = resp.read(2000000)
            final = resp.geturl()
        (OUT / f"{key}.html").write_bytes(raw)
        text = raw.decode("utf-8", "replace")
        print("OK", key, final, len(raw), flush=True)
        for match in re.finditer(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", text, re.I | re.S):
            href, inner = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
            inner = re.sub(r"\s+", " ", inner).strip()
            if href.startswith("data:"):
                continue
            if re.search(r"pdf|xlsx|xls|csv|download|report|table|hies|expenditure", href + " " + inner, re.I):
                print(" ", inner[:90], "|", href[:200], flush=True)
    except Exception as exc:
        print("FAIL", key, type(exc).__name__, str(exc)[:140], flush=True)
