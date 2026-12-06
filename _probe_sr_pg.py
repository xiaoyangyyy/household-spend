# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

def scan(name, keys, limit=25):
    reader = PdfReader(str(Path(r"D:\555\household-spend\_probe") / name))
    print("FILE", name, len(reader.pages), flush=True)
    hits = 0
    for index, page in enumerate(reader.pages):
        for line in (page.extract_text() or "").splitlines():
            low = " ".join(line.split()).lower()
            if any(key in low for key in keys) and "table" in low or "tabel" in low:
                print(index + 1, " ".join(line.split())[:180], flush=True)
                hits += 1
                if hits >= limit:
                    return
    print("hits", hits, flush=True)

scan("sr_hho_2017_2019.pdf", ("uitgav", "bested", "consumpt", "expend", "voeding"))
print("====", flush=True)
scan("pg_hies2009.pdf", ("expenditure", "consumption"))
