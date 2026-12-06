# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://cso.gov.tt/household-budgetary-survey-hbs/"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    html = response.read(500000).decode("utf-8", "replace")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
lines = [line for line in lines if line]
for line in lines:
    low = line.lower()
    if any(key in low for key in ("2008", "2009", "2015", "hbs", "expenditure", "consumption", "survey")):
        if len(line) < 240:
            print(line, flush=True)
