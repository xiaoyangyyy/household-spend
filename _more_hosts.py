import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://www.statistik.at/statistiken/bevoelkerung-und-soziales/einkommen-und-lebensbedingungen/konsumerhebung",
    "https://www.ine.pt/xportal/xmain?xpid=INE&xpgid=ine_indicadores&indOcorrCod=0009206&contexto=bd&selTab=tab2",
    "https://www.czso.cz/csu/czso/expenditures-and-consumption-of-households",
    "https://web.dzs.hr/Hrv_Eng/Pokazatelji/Osn_potrosnja.xlsx",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json,*/*"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(180)
            ctype = resp.headers.get("Content-Type", "")
        print("OK", resp.status, ctype[:40], url[:80], raw[:90].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:110], url[:70], flush=True)
