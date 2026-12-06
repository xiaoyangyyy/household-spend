# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_mw_pubs.html").read_text(encoding="utf-8", errors="replace")
# card titles
for pattern in (r'class="abp-[^"]*title[^"]*"[^>]*>(.*?)</', r'<h[23][^>]*>(.*?)</h[23]>', r'class="[^"]*card[^"]*"[^>]*>\s*<a[^>]*>(.*?)</a>'):
    pass
titles = re.findall(r'class="abp-ctb-title[^"]*"[^>]*>(.*?)</', html, re.S)
if not titles:
    titles = re.findall(r'abp-ctb-title[^>]*>(.*?)<', html, re.S)
print("titles", len(titles))
for title in titles[:20]:
    print(re.sub(r"\s+", " ", title).strip()[:180])
print("--- links with ihs or household in path")
for href in re.findall(r'href="([^"]+)"', html):
    if re.search(r"ihs|household|poverty|welfare", href, re.I) and "subtype=" not in href:
        print(href[:220])
