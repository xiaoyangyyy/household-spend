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
ROOT = Path(r"D:\555\household-spend\_probe")
pages = {
    "next_gm_demo.html": "https://www.gbosdata.org/data/4-demographic-and-socio-economic",
    "next_gm_dl.html": "https://www.gbosdata.org/downloads",
}
for name, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    with OPENER.open(req, timeout=40) as response:
        body = response.read()
        print(response.status, len(body), name, flush=True)
        (ROOT / name).write_bytes(body)
        html = body.decode("utf-8", "replace")
        n = 0
        for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
            t = re.sub(r"<[^>]+>", " ", text)
            t = re.sub(r"\s+", " ", t).strip()
            blob = (t + " " + href).lower()
            if re.search(r"household|expend|consum|pover|ihs|hies|budget|welfare|income", blob):
                print(t[:130], "=>", href[:200])
                n += 1
                if n >= 25:
                    break
        print("shown", n, flush=True)
