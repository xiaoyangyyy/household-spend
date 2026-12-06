import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
dest = Path(r"D:\555\household-spend\_probe")
for name in ("jov0040", "jov0025", "jov0050"):
    url = f"https://www.ksh.hu/stadat_files/jov/en/{name}.csv"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with OPENER.open(req, timeout=40) as resp:
            data = resp.read()
        (dest / f"hu_{name}.csv").write_bytes(data)
        text = data.decode("utf-8-sig", "replace")
        print("==", name, len(data), "lines", text.count("\n"), flush=True)
        print("\n".join(text.splitlines()[:8]), flush=True)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, str(exc)[:140], flush=True)
