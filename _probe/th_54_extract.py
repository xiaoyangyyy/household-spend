# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path

src = Path(r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip")
out = Path(r"D:\555\household-spend\_probe\th\y54n")
out.mkdir(exist_ok=True)
with zipfile.ZipFile(src) as archive:
    for name in archive.namelist():
        if name.endswith("ตาราง 1_N.xlsx"):
            target = out / "table1.xlsx"
            target.write_bytes(archive.read(name))
            print("wrote", target, target.stat().st_size)
