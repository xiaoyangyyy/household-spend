# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
import zipfile
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")


def main():
    url = "https://www.statistik.at/"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=30) as response:
        raw = response.read()
        print("at", response.status, len(raw), flush=True)
    (OUT / "at_de.html").write_bytes(raw)
    text = raw.decode("utf-8", "replace")
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', text, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        blob = (href + " " + plain).casefold()
        if any(n in blob for n in ("konsum", "haushalt", "lebenshalt", "ausgaben")) and href not in seen:
            seen.add(href)
            print(plain[:90], "|", href[:180], flush=True)
    dest = OUT / "th" / "Q2_2566.zip"
    req = urllib.request.Request(
        "https://www.nso.go.th/nsoweb/storage/survey_detail/2024/20240702120458_45867.zip",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with OPENER.open(req, timeout=90) as response:
        blob = response.read()
    dest.write_bytes(blob)
    print("zip", len(blob), blob[:4], flush=True)
    with zipfile.ZipFile(dest) as archive:
        for info in archive.infolist():
            print(info.file_size, info.filename, flush=True)


if __name__ == "__main__":
    main()
