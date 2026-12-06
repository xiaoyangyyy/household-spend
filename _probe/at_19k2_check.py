# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19K2-Tabelle_4-" in line and line.startswith("{") and "Ernährung, alkoholfreie" in line and "Insgesamt" in line]
print([(row["unit"], row["value"], row["statistic"]) for row in rows])
print("gaps", sum(1 for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19K2-" in line and "mehr/weniger" in line))
