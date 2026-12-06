import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
pages = {
    "ch.html": "https://statistik.admin.ch/de/themen/wirtschaftliche-soziale-situation-bevoelkerung/haushaltsbudget",
    "br.html": "https://www.ibge.gov.br/estatisticas/sociais/populacao/48756-pof-pesquisa-de-orcamentos-familiares-2024-2025.html",
    "sidra.json": "https://servicodados.ibge.gov.br/api/v3/agregados/6715/metadados",
}
for name, url in pages.items():
    print("==", name, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=40) as resp:
            data = resp.read()
            print(resp.status, len(data), (resp.headers.get("Content-Type") or "")[:40], flush=True)
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:180], flush=True)
        continue
    (OUT / name).write_bytes(data)
    text = data.decode("utf-8", errors="replace")
    links = re.findall(r"https?://[^\"'\s>]+\.(?:xlsx|xls|csv|zip)", text, flags=re.I)
    hrefs = re.findall(r'href="([^"]+)"', text, flags=re.I)
    print("abs", len(links), "href", len(hrefs), flush=True)
    for item in links[:15]:
        print(" ", item[:160])
    for item in hrefs:
        if any(x in item.lower() for x in ("xlsx", "xls", "csv", "download", "despesa", "ausgab")):
            print(" H", item[:180])
