# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_mg_epm.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
for href in re.findall(r'href="([^"]+)"', html, re.I):
    if re.search(r"pdf|download|fichier|document|epm|xls", href, re.I):
        print(href[:240])
print("--- text ---")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
for match in re.finditer(r".{0,80}(dépense|depense|consommation|pauvre|ménage|ariary|FCFA).{0,80}", text, re.I):
    print(match.group(0).strip()[:200])
