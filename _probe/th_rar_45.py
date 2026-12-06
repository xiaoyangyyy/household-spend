# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

SEVEN = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
for name in ("rj_20230503181401_91012.rar", "rD_20230503181514_82389.rar", "rJ_20230503181620_80205.rar", "r7_20230503180944_78279.rar"):
    path = root / name
    proc = subprocess.run([SEVEN, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    hits = [line for line in text.splitlines() if ".xls" in line.lower()]
    print("====", name, "files", len(hits), flush=True)
    for line in hits[:3]:
        print(line[-90:], flush=True)
    for line in hits:
        if "45" in line or "T3" in line or "T1" in line:
            print("hit", line[-90:], flush=True)
            break
