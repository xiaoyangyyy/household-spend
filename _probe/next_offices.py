# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
pages = {
    "dosm": "https://www.dosm.gov.my/portal-main/release-content/household-expenditure-survey-report--malaysia--states-",
    "be": "https://statbel.fgov.be/en/themes/households/household-budget-survey",
    "gr": "https://www.statistics.gr/en/statistics/-/publication/SFA05/",
    "cr": "https://www.inec.cr/estadisticas-fuentes/encuestas/encuesta-nacional-de-ingresos-y-gastos-de-los-hogares",
    "co": "https://www.dane.gov.co/index.php/estadisticas-por-tema/pobreza-y-condiciones-de-vida/encuesta-nacional-de-presupuestos-de-los-hogares-enph",
    "lk": "https://www.statistics.gov.lk/HIES/HIES2023",
}
out = Path(r"D:\555\household-spend\_probe")
for key, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(req, timeout=35) as response:
            body = response.read()
            print("OK", key, response.status, len(body), response.geturl(), flush=True)
            (out / f"next_{key}.html").write_bytes(body)
    except Exception as exc:
        print("FAIL", key, type(exc).__name__, flush=True)
