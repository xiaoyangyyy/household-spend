# -*- coding: utf-8 -*-
import json
from pathlib import Path

data = json.loads(Path(r"D:\555\household-spend\_probe\mw_terms.json").read_text(encoding="utf-8"))
for item in data:
    slug = item["slug"]
    if "household" in slug or "healthy" in slug or "poverty" in slug or "welfare" in slug:
        print(item["id"], item["count"], slug)
        for link in item["_links"].get("wp:post_type", []):
            print(" ", link["href"])
