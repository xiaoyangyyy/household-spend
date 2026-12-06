# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from urllib.parse import quote

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
base = "https://makstat.stat.gov.mk/PXWeb/api/v1/mk/MakStat/ZivotenStandard/AnketaZaPotrosuvackaDomakinstva/"
out = open(r"D:\555\household-spend\_probe\mk_meta.txt", "w", encoding="utf-8")
for name in ("150_ZivStand_mk_UPOTREBENI_ml.px", "275_ZivStand_mk_APDUPdo01_mk.px"):
    url = base + quote(name)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        meta = json.loads(response.read().decode("utf-8"))
    out.write("\n== " + name + " " + meta.get("title", "") + "\n")
    for var in meta["variables"]:
        texts = var.get("valueTexts", [])
        out.write(f"{var['code']} n={len(texts)} {var.get('text')} time={var.get('time')}\n")
        out.write("  " + " | ".join(texts[:12]) + (" ..." if len(texts) > 12 else "") + "\n")
out.close()
print("ok")
