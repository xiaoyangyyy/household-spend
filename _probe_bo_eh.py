# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.ine.gob.bo/index.php/estadisticas-sociales/empleo-mercado-laboral/encuesta-de-hogares/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=20) as response:
    raw = response.read(300000)
    if raw[:2] == b"\x1f\x8b":
        import gzip
        raw = gzip.decompress(raw)
    html = raw.decode("utf-8", "replace")
print("status", response.status, len(html), flush=True)
for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
    blob = (href + " " + label).lower()
    if any(key in blob for key in ("gasto", "ingreso", "consumo", "xls", "pdf", "cuadro", "hogar", "presupuesto")):
        print(href[:160], "|", label[:110], flush=True)
