# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
YEARS = [
    ("eSD", "2"), ("YE", "2"), ("Q2", "2"), ("V7", "2"), ("4I", "2"),
    ("4G", "1"), ("4X", "2"), ("4b", "1"), ("4K", "2"),
]


def main():
    for sub, menu in YEARS:
        url = f"https://www.nso.go.th/nsoweb/nso/getSurveyFile?code=qC&subcode={sub}&type_menu={menu}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(req, timeout=25) as response:
            raw = response.read().decode("utf-8", "replace")
        hrefs = re.findall(r'href="([^"]+)"', raw)
        names = re.findall(r">([^<]{4,80})<", raw)
        files = [h for h in hrefs if re.search(r"\.(xls|xlsx|pdf|csv|zip)", h, re.I)]
        print(sub, "files", len(files), flush=True)
        for href in files:
            print(" ", href, flush=True)
        interesting = [re.sub(r"\s+", " ", n).strip() for n in names if re.search(r"xls|ตาราง|รายจ่าย|excel", n, re.I)]
        for name in interesting[:12]:
            print("  n", name, flush=True)


if __name__ == "__main__":
    main()
