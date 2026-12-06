# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
for path in sorted(root.glob("at_*.xml")):
    text = path.read_text(encoding="utf-8")
    print(path.name, "spaces", text.count("<text:s"), "spans", text.count("<text:span"))
