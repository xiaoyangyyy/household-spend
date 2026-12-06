import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\my_open.html").read_text(encoding="utf-8", errors="replace")
ids = re.findall(r'\{"id":"(/data-catalogue/[^"]+)","name_en":"([^"]+)"', text)
print("catalogues", len(ids))
for item_id, name in ids:
    blob = item_id + " " + name
    if re.search(r"hies|household|expenditure|income", blob, re.I):
        print(item_id, "|", name)
