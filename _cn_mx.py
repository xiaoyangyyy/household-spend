import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
jobs = {
    "cn_2024.xls": "https://www.stats.gov.cn/sj/zxfb/202501/P020250117332792492637.xls",
    "mx.html": "https://www.inegi.org.mx/app/tabulados/interactivos/?idrt=54&opc=t&pxq=Hogares_Hogares_12_60ab9bc6-fec2-4737-a8a5-3d3b435398b6",
}
for name, url in jobs.items():
    print("==", name, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=40) as resp:
            data = resp.read(400000)
            print(resp.status, len(data), (resp.headers.get("Content-Type") or "")[:50], flush=True)
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:180], flush=True)
        continue
    (OUT / name).write_bytes(data)
    print(data[:16], flush=True)
