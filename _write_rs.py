# -*- coding: utf-8 -*-
"""Serbian Household Budget Survey bulletin 2025, expenditure lines only."""
import json
import re
from pathlib import Path

import pymupdf

PDF = Path(r"D:\555\household-spend\_probe\rs_2025.pdf")
OUT = Path(r"D:\555\household-spend\rs_hbs.jsonl")
URL = "https://publikacije.stat.gov.rs/G2026/PdfE/G20265734.pdf"

YEAR_COLS = [("2022", 230), ("2023", 276), ("2024", 322), ("2025", 366)]
GEO_COLS = [
    ("Република Србија", 204),
    ("Београдски регион", 240),
    ("Регион Војводине", 276),
    ("Регион Шумадије и Западне Србије", 312),
    ("Регион Јужне и Источне Србије", 348),
]
SLUG = {
    "Сва домаћинства": "HH",
    "Република Србија": "RS",
    "Београдски регион": "BG",
    "Регион Војводине": "VO",
    "Регион Шумадије и Западне Србије": "SU",
    "Регион Јужне и Источне Србије": "JU",
}
META = {
    "1.1": {
        "unit": "RSD",
        "statistic": "месечни просек по домаћинству",
        "kind": "year",
        "breakdown": "Сва домаћинства",
        "ymin": 175,
        "consumption_only": True,
    },
    "1.2": {
        "unit": "%",
        "statistic": "структура",
        "kind": "year",
        "breakdown": "Сва домаћинства",
        "ymin": 155,
        "consumption_only": True,
    },
    "3.1": {
        "unit": "RSD",
        "statistic": "месечни просек по домаћинству",
        "kind": "geo",
        "breakdown": "Сва домаћинства",
        "ymin": 212,
    },
    "3.2": {
        "unit": "%",
        "statistic": "структура",
        "kind": "geo",
        "breakdown": "Сва домаћинства",
        "ymin": 212,
    },
    "3.4": {
        "unit": "RSD",
        "statistic": "месечни просек по домаћинству",
        "kind": "geo",
        "breakdown": "Градско подручје",
        "ymin": 212,
    },
    "3.5": {
        "unit": "%",
        "statistic": "структура",
        "kind": "geo",
        "breakdown": "Градско подручје",
        "ymin": 212,
    },
    "3.7": {
        "unit": "RSD",
        "statistic": "месечни просек по домаћинству",
        "kind": "geo",
        "breakdown": "Остало подручје",
        "ymin": 212,
    },
    "3.8": {
        "unit": "%",
        "statistic": "структура",
        "kind": "geo",
        "breakdown": "Остало подручје",
        "ymin": 212,
    },
}
SKIP_BITS = ("анкетираних", "Оцењени број", "Просечан број", "Месечни просек")


def parse_num(token):
    text = token.replace("\u00a0", "").replace(" ", "")
    if not re.fullmatch(r"\d+(?:,\d+)?", text):
        return None
    if "," in text:
        return float(text.replace(",", "."))
    return int(text)


def nearest(x, cols):
    name, center = min(cols, key=lambda item: abs(x - item[1]))
    if abs(x - center) > 18:
        return None
    return name


def table_id(page):
    for word in page.get_text("words"):
        x0, y0, text = word[0], word[1], word[4]
        if y0 < 90 and x0 < 90 and re.fullmatch(r"\d+\.\d+\.", text):
            return text[:-1]
    return None


BLANKS = {"-", "–", "—", "...", "…", ".", ".."}


def lines_of(page, ymin):
    buckets = {}
    for word in page.get_text("words"):
        x0, y0, text = word[0], word[1], word[4]
        if y0 < ymin or y0 > 768 or text == "stat.gov.rs":
            continue
        buckets.setdefault(round(y0), []).append((x0, text))
    lines = []
    for y in sorted(buckets):
        sr, en, nums = [], [], []
        blank = False
        for x, text in buckets[y]:
            if x < 190:
                sr.append((x, text))
            elif x < 385 and parse_num(text) is not None:
                nums.append((x, text))
            elif x < 385 and text in BLANKS:
                blank = True
            elif x >= 388 and text not in {"...", "…"}:
                en.append((x, text))
        lines.append({"y": y, "sr": sr, "en": en, "nums": nums, "blank": blank})
    return lines


def categories_on(page, meta):
    lines = lines_of(page, meta["ymin"])
    anchors = [i for i, line in enumerate(lines) if line["nums"] or line["blank"]]
    if not anchors:
        return []
    groups = {i: [] for i in anchors}
    for i, line in enumerate(lines):
        anchor = min(anchors, key=lambda a: (abs(line["y"] - lines[a]["y"]), a))
        groups[anchor].append(i)
    found = []
    cols = YEAR_COLS if meta["kind"] == "year" else GEO_COLS
    for anchor in anchors:
        parts = [lines[i] for i in groups[anchor]]
        sr = [pair for part in parts for pair in sorted(part["sr"])]
        en = [pair for part in parts for pair in sorted(part["en"])]
        category = re.sub(r"\s+", " ", " ".join(text for _, text in sr)).strip()
        category_en = re.sub(r"\s+", " ", " ".join(text for _, text in en)).strip()
        if not category or any(bit in category for bit in SKIP_BITS):
            continue
        indent = 0 if min(x for x, _ in sr) < 61 else 1
        cells = {}
        clash = False
        for x, text in lines[anchor]["nums"]:
            key = nearest(x, cols)
            value = parse_num(text)
            if key is None or value is None:
                print("unplaced", text, x, category[:40])
                continue
            if key in cells:
                clash = True
            cells[key] = value
        if not cells:
            if not (lines[anchor]["blank"] and not lines[anchor]["nums"]):
                print("skip empty", category[:60])
            continue
        if clash:
            print("skip clash", category[:60], cells)
            continue
        found.append((category, category_en, indent, cells))
    return found


def main():
    doc = pymupdf.open(PDF)
    seen = []
    for i, page in enumerate(doc):
        tid = table_id(page)
        if tid in META:
            seen.append((i + 1, tid))
    print("pages", seen)
    rows = []
    counters = {}
    started = {}
    for i, page in enumerate(doc):
        tid = table_id(page)
        meta = META.get(tid)
        if not meta:
            continue
        for category, category_en, indent, cells in categories_on(page, meta):
            if meta.get("consumption_only"):
                if "Лична потрошња" in category:
                    started[tid] = True
                if not started.get(tid):
                    continue
                if "Приходи" in category or "Пензије" in category:
                    continue
            counters[tid] = counters.get(tid, 0) + 1
            n = counters[tid]
            for key, value in cells.items():
                if meta["kind"] == "year":
                    geo, year = meta["breakdown"], key
                else:
                    geo, year = key, "2025"
                record = {
                    "id": f"RS-HBS-{tid}-{n}-{SLUG[geo]}-{year}",
                    "geo": geo,
                    "year": year,
                    "category": category,
                    "indent": indent,
                    "breakdown": meta["breakdown"],
                    "statistic": meta["statistic"],
                    "value": value,
                    "unit": meta["unit"],
                    "source": "stat-rs-hbs",
                    "table": tid,
                    "source_url": URL,
                    "authority": "Републички завод за статистику",
                    "text_language": "sr",
                }
                if category_en:
                    record["category_en"] = category_en
                rows.append(record)
    ids = [row["id"] for row in rows]
    print("rows", len(rows), "unique", len(set(ids)))
    for row in rows:
        if row["table"] in {"1.1", "1.2", "3.1", "3.2"} and row["n"] if False else False:
            pass
    interesting = [
        row
        for row in rows
        if row["category"].startswith("Храна")
        or row["category"].startswith("Хлеб")
        or row["category"].startswith("Лична потрошња")
        or "Материјал за одржавање" in row["category"]
        or row["category"].startswith("Стварна")
        or row["category"].startswith("Услуге за одржавање")
    ]
    for row in interesting:
        if row["geo"] in {"Република Србија", "Сва домаћинства", "Београдски регион"} and row["year"] in {"2025", "2022"}:
            print(row["table"], row["year"], row["geo"], row["indent"], row["value"], row["unit"], row["category"][:70], "|", row.get("category_en", "")[:60])
    with OUT.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("--- 3.1 republic")
    for row in rows:
        if row["table"] == "3.1" and row["geo"] == "Република Србија":
            print(f"{row['indent']} {row['value']:8} {row['category']}")
    print("--- 1.1")
    for row in rows:
        if row["table"] == "1.1" and row["year"] == "2025":
            print(row["indent"], row["value"], row["category"], "|", row.get("category_en", ""))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
