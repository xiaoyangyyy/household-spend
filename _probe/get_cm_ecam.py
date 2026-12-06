# -*- coding: utf-8 -*-
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend\_probe")
pages = {
    "next_cm_social.html": "https://ins-cameroun.cm/domaine/statistiques-demographiques-et-sociales/",
    "next_cm_ecam.json": "https://ins-cameroun.cm/wp-json/wp/v2/posts?search=ECAM&per_page=20",
    "next_cm_menage.json": "https://ins-cameroun.cm/wp-json/wp/v2/posts?search=consommation%20menages&per_page=20",
}
for name, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            print(response.status, len(body), name, response.headers.get("Content-Type"), flush=True)
            (ROOT / name).write_bytes(body)
    except urllib.error.HTTPError as exc:
        print("HTTPError", exc.code, name, flush=True)
    except Exception as exc:
        print(type(exc).__name__, name, flush=True)
path = ROOT / "next_cm_ecam.json"
if path.exists() and path.stat().st_size > 20:
    rows = json.loads(path.read_text(encoding="utf-8"))
    print("ecam posts", len(rows), flush=True)
    for row in rows:
        title = row.get("title", {}).get("rendered", "")
        print(title[:140], "=>", row.get("link"), flush=True)
path = ROOT / "next_cm_menage.json"
if path.exists() and path.stat().st_size > 20:
    rows = json.loads(path.read_text(encoding="utf-8"))
    print("menage posts", len(rows), flush=True)
    for row in rows:
        title = row.get("title", {}).get("rendered", "")
        print(title[:140], "=>", row.get("link"), flush=True)
