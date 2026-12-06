import ssl
import urllib.request
from pathlib import Path

import openpyxl
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://dam-api.bfs.admin.ch/hub/api/dam/assets/36826656/master"
dest = Path(r"D:\555\household-spend\_probe\ch_detail.xlsx")
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
wb = openpyxl.load_workbook(dest, read_only=True, data_only=True)
print("sheets", wb.sheetnames)
ws = wb[wb.sheetnames[0]]
for i, row in enumerate(ws.iter_rows(max_row=18, values_only=True)):
    cells = [(j, v) for j, v in enumerate(row) if v not in (None, "")]
    print(i, cells[:14])
wb.close()
