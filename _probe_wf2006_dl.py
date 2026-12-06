# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "wf2006_p56.pdf": "https://www.statistique.wf/wp-content/uploads/sites/9/2019/01/EBF_2005-2006_RAPPORT-GENERAL-56-106.pdf",
    "wf2006_synth.pdf": "https://www.statistique.wf/wp-content/uploads/sites/9/2019/01/EBF_2005-2006_Synthese.pdf",
}
for name, url in FILES.items():
    print("GET", name, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=60) as response:
            data = response.read()
            print(" ", response.status, len(data), data[:5], flush=True)
            (OUT / name).write_bytes(data)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
