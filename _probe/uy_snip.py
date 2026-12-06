# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\uy_surveys.html").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
for word in ("gasto", "hogar", "ingreso", "EGIH", "presupuesto"):
    print(word, text.casefold().count(word.casefold()))
for match in re.finditer(r".{40}(gasto|hogar|ingreso|EGIH).{40}", text, re.I):
    print(match.group(0).replace("\n", " "))
