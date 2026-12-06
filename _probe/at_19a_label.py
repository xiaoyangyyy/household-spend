# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8")]
new = [row for row in rows if row["id"].startswith("AT-KE-19A-")]
glued = sorted({row["category"] for row in new if re.search(r"\d\S|\S\d", row["category"]) and re.search(r"[A-Za-zÄÖÜäöü].*\d|\d.*[A-Za-zÄÖÜäöü]", row["category"])})
print("glued", glued[:20], "n", len(glued))
print("eq label", next(row["category"] for row in new if "Tabelle_4_1b" in row["id"] and row["value"] == 2160 and row["unit"] == "Euro" and row["geo"] == "Österreich"))
print("eq state", next(row["value"] for row in new if "Tabelle_4_3b" in row["id"] and row["geo"] == "Österreich" and row["unit"] == "Euro" and "insgesamt" in row["category"]))
print("food 2024", next(row["value"] for row in rows if row["id"].startswith("AT-KE-Tab_1a-") and row.get("category_code") == "01" and row["unit"] == "Euro"))
print("counts", sum(1 for row in new if row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"]))
