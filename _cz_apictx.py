import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\cz_sru.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r".{80}api/.{80}", text):
    print(match.group(0).replace("\n", " ")[:200])
    print("---")
