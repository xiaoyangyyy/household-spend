# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend\_probe")
url = "https://cso.gov.tt/household-budgetary-survey-hbs/"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    html = response.read(800000).decode("utf-8", "replace")
at = html.lower().find("consumption expenditure shares")
print(html[at:at + 4000].replace("\n", " ")[:4000], flush=True)
FILES = {
    "tt_exp.xls": "https://cso.gov.tt/wp-content/uploads/2021/09/Expenditure.xls",
    "tt_5_1.xls": "https://cso.gov.tt/wp-content/uploads/2022/05/5_1-Avg-Mthly-House-Consumption-Expenditure-by-Expend-Divison-and-Area-of-Residence.xls",
    "tt_5_2.xls": "https://cso.gov.tt/wp-content/uploads/2022/05/5_2-Per-Dist-of-Avg-Mthly-House-Consumption-Expenditure-by-Expend-Division-and-Area-of-Residence.xls",
}
for name, file_url in FILES.items():
    dest = ROOT / name
    req = urllib.request.Request(file_url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        data = response.read()
    dest.write_bytes(data)
    print("saved", name, len(data), flush=True)
