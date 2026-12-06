# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
for path in sorted(root.glob("4I_*.rar")):
    proc = subprocess.run([exe, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    print("====", path.name, flush=True)
    for line in text.splitlines():
        if ".xls" not in line.lower():
            continue
        tail = line.split("\\")[-1]
        stem = tail.lower().replace(" ", "")
        if stem.startswith("table6") or stem.startswith("table7") or "6_" in stem or "7_" in stem:
            print(tail, flush=True)
