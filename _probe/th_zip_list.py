# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path

for path in Path(r"D:\555\household-spend\_probe\th").glob("*.zip"):
    print("====", path.name, path.stat().st_size)
    try:
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist()[:25]:
                print(name)
            print("count", len(archive.namelist()))
    except zipfile.BadZipFile as exc:
        print("bad", exc)
