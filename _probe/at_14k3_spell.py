# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\at_14k3.xml").read_text(encoding="utf-8")
for key in ("Äquvalenzeinkommen", "Äquivalenzeinkommen"):
    print(key, text.count(key))
