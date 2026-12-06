# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\gh_surveys.html").read_text(encoding="utf-8", errors="replace")
home = Path(r"D:\555\household-spend\_probe\gh_home.html").read_text(encoding="utf-8", errors="replace")
for label, text in (("survey", html), ("home", home)):
    urls = set(re.findall(r"https?://[^\"'\\ ]+", text))
    paths = set(re.findall(r"/api/[^\"'\\ ]+", text))
    print(label, "urls", len(urls), "api", len(paths))
    for item in sorted(paths)[:30]:
        print(" ", item[:180])
    for item in sorted(urls):
        if re.search(r"api|glss|publication|pdf", item, re.I):
            print(" ", item[:220])
