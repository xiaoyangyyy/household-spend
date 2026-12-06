# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
for path in sorted(root.glob("Mp_*.rar")):
    proc = subprocess.run([exe, "l", str(path)], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    names = []
    for line in text.splitlines():
        if ".xls" in line.lower():
            names.append(line[-70:])
    print("====", path.name, len(names), flush=True)
    for name in names[:8]:
        print(name, flush=True)
