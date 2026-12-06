# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe\th")
OUT.mkdir(exist_ok=True)
YEARS = [
    ("eSD", "2"), ("YE", "2"), ("Q2", "2"), ("V7", "2"), ("4I", "2"),
    ("4G", "1"), ("4X", "2"), ("4b", "1"), ("4K", "2"), ("H6", "1"),
    ("uG", "2"), ("ud", "1"), ("uf", "2"), ("tc", "1"), ("t8", "2"),
    ("tf", "1"), ("Mp", "2"), ("My", "1"), ("Mm", "1"), ("rJ", "1"),
    ("rD", "1"), ("rj", "1"), ("r7", "1"),
]


def main():
    found = []
    for sub, menu in YEARS:
        url = f"https://www.nso.go.th/nsoweb/nso/getSurveyFile?code=qC&subcode={sub}&type_menu={menu}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(req, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        html = payload.get("html") or ""
        for label, href in re.findall(r"<li[^>]*>(.*?)<a href=\"([^\"]+)\"", html, re.S):
            name = re.sub(r"<[^>]+>", " ", label)
            name = re.sub(r"\s+", " ", name).strip()
            if re.search(r"\.(zip|xls|xlsx)(\?|$)", href, re.I) or "excel" in name.casefold():
                found.append((sub, name, href))
                print(sub, name[:80], href, flush=True)
    print("found", len(found), flush=True)
    for sub, name, href in found:
        dest = OUT / f"{sub}_{Path(href).name}"
        if dest.exists() and dest.stat().st_size > 1000:
            print("have", dest.name, flush=True)
            continue
        req = urllib.request.Request(href, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(req, timeout=120) as response:
            raw = response.read()
        dest.write_bytes(raw)
        print("got", dest.name, len(raw), raw[:4], flush=True)


if __name__ == "__main__":
    main()
