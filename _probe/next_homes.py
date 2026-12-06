# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
path = Path(r"D:\555\household-spend\_probe\my_hes_file.bin")
raw = path.read_bytes()[:8]
print("bin", path.stat().st_size, raw, flush=True)
pages = (
    "https://www.ine.gob.cl/estadisticas/sociales/ingresos-y-gastos/encuesta-de-presupuestos-familiares",
    "https://eng.stat.gov.tw/News_Content.aspx?n=2401&s=233274",
    "https://open.dosm.gov.my/data-catalogue",
)
out = Path(r"D:\555\household-spend\_probe")
for url in pages:
    name = url.split("/")[2].split(".")[-2]
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            final = response.geturl()
            print("OK", response.status, len(body), final, flush=True)
            (out / f"next_{name}.html").write_bytes(body)
    except Exception as exc:
        print("FAIL", type(exc).__name__, url, flush=True)
