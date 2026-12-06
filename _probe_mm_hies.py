# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request(
    "https://www.csostat.gov.mm/Home/HouseholdSH",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=40) as response:
    html = response.read(800000).decode("utf-8", "replace")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
start = 0
for index, line in enumerate(lines):
    if "Household Income" in line or "Family Expenditure" in line or "Per Capita" in line:
        start = max(0, index - 5)
        break
for line in lines[start:start + 80]:
    print(line, flush=True)
