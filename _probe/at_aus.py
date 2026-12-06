# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OUT = Path(r"D:\555\household-spend\_probe")
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(name, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with OPENER.open(req, timeout=30) as response:
        raw = response.read()
        print(name, response.status, len(raw), response.headers.get("Content-Type", "")[:40], flush=True)
    (OUT / name).write_bytes(raw)
    return raw


def main():
    raw = fetch(
        "at_aus.html",
        "https://www.statistik.at/statistiken/bevoelkerung-und-soziales/ausgaben-und-ausstattung-privater-haushalte/ausgaben",
    )
    text = raw.decode("utf-8", "replace")
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', text, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        blob = (href + " " + plain).casefold()
        if href in seen:
            continue
        if any(n in blob for n in (".xls", ".ods", ".csv", ".pdf", "konsum", "coicop", "tabelle", "download", "ausgaben")):
            seen.add(href)
            print(plain[:100], "|", href[:200], flush=True)
    try:
        api = fetch("am_api.json", "https://statbank.armstat.am/pxweb/api/v1/hy/ArmStatBank/")
        data = json.loads(api.decode("utf-8"))
        items = data if isinstance(data, list) else data.get("variables") or data
        print("api type", type(data).__name__, flush=True)
        if isinstance(data, list):
            for item in data:
                text = json.dumps(item, ensure_ascii=False)
                if any(n in text.casefold() for n in ("տնտես", "սպառ", "household", "liv")):
                    print(text[:220], flush=True)
        else:
            print(str(data)[:400], flush=True)
    except Exception as exc:
        print("api", type(exc).__name__, exc, flush=True)


if __name__ == "__main__":
    main()
