# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("sr_hho_2017_2019.pdf", "pg_hies2009.pdf", "nc_bdf.pdf", "dz_consfinal.pdf", "gw_condicao.pdf"):
    path = ROOT / name
    reader = PdfReader(str(path))
    cover = " ".join((reader.pages[0].extract_text() or "").split())
    print(name, "pages", len(reader.pages), cover[:240], flush=True)
    hits = 0
    for index, page in enumerate(reader.pages[:16]):
        for line in (page.extract_text() or "").splitlines():
            low = line.lower()
            if "expend" in low or "dépense" in low or "consum" in low or "gasto" in low:
                print(" ", index + 1, " ".join(line.split())[:170], flush=True)
                hits += 1
                if hits >= 8:
                    break
        if hits >= 8:
            break
    print("====", flush=True)
