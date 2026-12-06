import html
import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\rs_budget.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r"https?:[^\"'\\ ]+\.(?:xlsx|xls|pdf)", text, flags=re.I):
    print(html.unescape(match.group(0))[:220])
print("--- titles ---")
for match in re.finditer(r"Household Budget Survey[^\"<]{0,40}", text):
    print(match.group(0)[:80])
