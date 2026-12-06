# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

SEVEN = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
seen = set()
for path in sorted(root.glob("*.rar")):
    prefix = path.name.split("_")[0]
    if prefix in seen:
        continue
    seen.add(prefix)
    print("====", path.name, path.stat().st_size, flush=True)
    proc = subprocess.run([SEVEN, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    for line in text.splitlines():
        if "D...." in line or "....A" in line or line.strip().endswith(".xls") or ".xls" in line.lower():
            print(line[:160], flush=True)
