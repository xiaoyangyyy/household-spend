# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
dest = Path(r"D:\555\household-spend\_probe\mv_hies2016_exp.pdf")
url = "https://statisticsmaldives.gov.mv/mbs/wp-content/uploads/2016/03/HIES-Report-2016-Expenditure.pdf"
if dest.exists() and dest.stat().st_size > 50000:
    print("have", dest.stat().st_size, flush=True)
else:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=90) as response:
        data = response.read()
    dest.write_bytes(data)
    print("saved", len(data), flush=True)
