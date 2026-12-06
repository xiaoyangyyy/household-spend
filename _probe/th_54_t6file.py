# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path

src = Path(r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip")
out = Path(r"D:\555\household-spend\_probe\th\y54n")
out.mkdir(exist_ok=True)
with zipfile.ZipFile(src) as archive:
    raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 6_N.xlsx")][0])
(out / "table6.xlsx").write_bytes(raw)
print("table6", (out / "table6.xlsx").stat().st_size)
