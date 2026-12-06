# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
for name in ("next_la.html", "next_fj.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name, len(html), flush=True)
    texts = re.findall(r">([^<]{8,160})<", html)
    n = 0
    for text in texts:
        t = re.sub(r"\s+", " ", text).strip()
        if re.search(r"survey|expend|consum|household|budget|income|socio|report|publication|living", t, re.I):
            print(t[:160])
            n += 1
            if n >= 25:
                break
    print("shown", n, flush=True)
