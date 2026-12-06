import html
import json
import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\rs_budget.html").read_text(encoding="utf-8", errors="replace")
raw = html.unescape(re.search(r'source="(\{.*?\})"', text).group(1))
data = json.loads(raw)
pub = next(item for item in data["Publications"] if item.get("Title") == "Household Budget Survey,  2025")
print(json.dumps(pub, ensure_ascii=False)[:2500])
