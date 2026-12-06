import json
import re
from pathlib import Path

data = json.loads(Path(r"D:\555\household-spend\_probe\hbs_str.json").read_text(encoding="utf-8"))
print("label", data.get("label"))
print("source", data.get("source"))
print("updated", data.get("updated"))
dim = data["dimension"]
print("id", data["id"])
print("size", data["size"])
for key in data["id"]:
    cat = dim[key]["category"]
    labels = cat.get("label") or {}
    index = cat.get("index") or {}
    print("---", key, "n", len(index) if isinstance(index, dict) else len(index))
    if isinstance(labels, dict):
        items = list(labels.items())[:8]
        print(items)
print("values", len(data.get("value") or {}))
print("role", dim.get("role"))

exp = json.loads(Path(r"D:\555\household-spend\_probe\hbs_exp_head.json").read_text(encoding="utf-8"))
print("EXP", exp.get("label"))
print("EXP id", exp.get("id"), "size", exp.get("size"), "values", len(exp.get("value") or {}))
for key in exp["id"]:
    cat = exp["dimension"][key]["category"]
    labels = cat.get("label") or {}
    index = cat.get("index") or {}
    print("---", key, "n", len(index) if isinstance(index, dict) else "list")
    if isinstance(labels, dict):
        print(list(labels.items())[:6])

html = Path(r"D:\555\household-spend\_probe\jp.html").read_text(encoding="iso-8859-1", errors="replace")
for href in re.findall(r'href="([^"]+)"', html):
    if any(x in href.lower() for x in (".xls", ".xlsx", "excel", "table")):
        print("JP", href)
