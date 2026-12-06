import re
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def show(path):
    url = "https://www.nsi.bg" + path
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with OPENER.open(req, timeout=40) as resp:
        html = resp.read().decode("utf-8", "replace")
    print("==", path, len(html), flush=True)
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
        low = (href + " " + label).lower()
        if any(k in low for k in (".xls", ".xlsx", ".csv", "expend", "consumption", "coicop", "food", "total")) and "press-release" not in low and "file/" not in low:
            print(href[:150], "|", label[:120])


for path in ("/en/statistical-data/254", "/en/statistical-data/253", "/en/statistical-data/251"):
    show(path)
