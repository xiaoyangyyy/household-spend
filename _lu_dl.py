import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://lustat.statec.lu/rest/data/LU1,DSD_EBM@DF_C1305,1.0/EUR.EBM.A._T._T._T.._Z._Z._Z._Z?format=csvfilewithlabels"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.sdmx.data+csv"})
dest = Path(r"D:\555\household-spend\_probe\lu_c1305.csv")
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
text = data.decode("utf-8-sig")
print("lines", text.count("\n"), flush=True)
print(text.splitlines()[1][:350], flush=True)
