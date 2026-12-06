import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\my_hies_cat.html").read_text(encoding="utf-8", errors="replace")
print("csv head")
print(Path(r"D:\555\household-spend\_probe\my_hies_state.csv").read_text(encoding="utf-8")[:400])
print("--- ids")
for item in sorted(set(re.findall(r"hies_[a-z0-9_]+", text))):
    print(item)
print("--- related")
for match in re.finditer(r"related_datasets.{0,800}", text):
    print(re.sub(r"\s+", " ", match.group(0))[:800])
    break
