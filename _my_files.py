import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\my_hies_cat.html").read_text(encoding="utf-8", errors="replace")
for match in re.findall(r"https://storage\.dosm\.gov\.my/[^\"'< ]+", text):
    print(match.split("&")[0][:160])
print("--- title bits")
for match in re.finditer(r".{40}(mean|expenditure|food|COICOP|state).{40}", text, re.I):
    snippet = re.sub(r"\s+", " ", match.group(0))
    if "storage" in snippet or "font" in snippet:
        continue
    print(snippet[:160])
