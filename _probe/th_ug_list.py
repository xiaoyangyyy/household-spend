# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
for path in sorted(root.glob("uG_*.rar")):
    proc = subprocess.run([exe, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    print("====", path.name, flush=True)
    for line in text.splitlines():
        lower = line.lower()
        if ".xls" not in lower:
            continue
        tail = line.split("\\")[-1]
        if any(token in tail.lower() for token in ("table 6", "table 7", "table6", "table7")):
            print(tail, flush=True)
