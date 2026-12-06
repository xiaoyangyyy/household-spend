# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OUT = Path(r"D:\555\household-spend\_probe")
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.nso.go.th/nsoweb/nso/survey_detail/qC?set_lang=th"


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=30) as response:
        raw = response.read()
        print(response.status, len(raw), response.headers.get("Content-Type", "")[:60], flush=True)
    (OUT / "th_ses.html").write_bytes(raw)
    text = raw.decode("utf-8", "replace")
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    print("title", re.sub(r"\s+", " ", title.group(1))[:160] if title else "", flush=True)
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', text, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        key = href
        if key in seen:
            continue
        seen.add(key)
        blob = (href + " " + plain).casefold()
        if any(n in blob for n in (".xls", ".pdf", ".csv", "download", "stat", "รายจ่าย", "ค่าใช้", "table", "excel")):
            print(plain[:90], "|", href[:180], flush=True)


if __name__ == "__main__":
    main()
