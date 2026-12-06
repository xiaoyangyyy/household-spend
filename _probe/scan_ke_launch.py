# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\ke_launch.html").read_text(encoding="utf-8", errors="replace")
print("pdf count", html.lower().count(".pdf"))
article = re.search(r'class="entry-content[^"]*"(.*?)</div>', html, re.S | re.I)
if not article:
    article = re.search(r"<article(.*?)</article>", html, re.S | re.I)
text = article.group(1) if article else html
text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
plain = re.sub(r"<[^>]+>", " ", text)
plain = re.sub(r"\s+", " ", plain)
print(plain[:2500])
print("--- links ---")
for href, label in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', text, re.S | re.I):
    label = re.sub(r"<[^>]+>", " ", label)
    label = re.sub(r"\s+", " ", label).strip()
    print(label[:100], "=>", href[:200])
