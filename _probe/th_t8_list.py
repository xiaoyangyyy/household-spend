# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
for path in sorted(root.glob("t8_*.rar")):
    proc = subprocess.run([exe, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    names = [line[-60:] for line in text.splitlines() if ".xls" in line.lower()]
    print("====", path.name, len(names), flush=True)
    for name in names:
        if any(token in name for token in (" 6", " 7", "6_", "7_", "T6", "T7")):
            print(name, flush=True)
