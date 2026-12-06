# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
for path in sorted(root.glob("uf_*.rar")):
    proc = subprocess.run([exe, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    names = [line[-55:] for line in text.splitlines() if ".xls" in line.lower() and any(token in line for token in (" 6", " 7", "6_", "7_"))]
    print("====", path.name, flush=True)
    for name in names:
        print(name, flush=True)
