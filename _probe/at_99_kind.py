# -*- coding: utf-8 -*-
import importlib.util

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
rows = []
mod.parse_1999(rows)
wien = [row for row in rows if row["geo"] == "Wien" and "Lebensmittel" in row["category"]]
for row in wien:
    print(row["statistic"], row["unit"], row["value"], repr(row["category"]))
print("kinds", sorted({row["statistic"] for row in rows if row["id"].startswith("AT-KE-99-Tabelle_2-")}))
