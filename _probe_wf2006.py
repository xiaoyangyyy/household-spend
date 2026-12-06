# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.statistique.wf/2012/09/13/enquete-budget-des-familles-2005-2006/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=20) as response:
    html = response.read(400000).decode("utf-8", "replace")
print("len", len(html), flush=True)
for match in re.findall(r"/download/[^\"']+", html):
    print(match[:180], flush=True)
print("--- text ---", flush=True)
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
lines = [line for line in lines if line and any(key in line.lower() for key in ("2005", "2006", "dépense", "depense", "pdf", "tableau", "revenu", "budget"))]
for line in lines[:30]:
    print(line[:160], flush=True)
