# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

PDF = r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf"
NUMBER = re.compile(r"^\d+(?:\.\d+)?$")
CODE = re.compile(r"^0\d{4,}$")


def tokens_of(page):
    found = []

    def visitor(text, cm, tm, font_dict, font_size):
        piece = text.strip()
        if piece:
            found.append((tm[5], tm[4], piece))

    page.extract_text(visitor_text=visitor)
    return found


def rows_from(tokens, x_min, x_max):
    chosen = [(y, x, text) for y, x, text in tokens if x_min <= x < x_max]
    chosen.sort(key=lambda item: (-item[0], item[1]))
    grouped = []
    for y, x, text in chosen:
        if grouped and abs(grouped[-1][0] - y) <= 1.6:
            grouped[-1][1].append((x, text))
        else:
            grouped.append((y, [(x, text)]))
    stitched = []
    for y, cells in grouped:
        digits = [(x, text) for x, text in cells if re.fullmatch(r"\d", text)]
        if len(digits) == len(cells) and stitched:
            previous = stitched[-1][1]
            used = set()
            for x, text in digits:
                candidates = [
                    (index, px, ptext)
                    for index, (px, ptext) in enumerate(previous)
                    if NUMBER.match(ptext) and 0 <= x - px <= 18
                ]
                if not candidates:
                    continue
                index, _px, ptext = max(candidates, key=lambda item: item[1])
                previous[index] = (_px, ptext + text)
                used.add(x)
            if len(used) == len(digits):
                continue
        stitched.append((y, cells))
    return stitched


def merge_fragments(cells):
    cells = sorted(cells, key=lambda item: item[0])
    merged = []
    for x, text in cells:
        if merged:
            px, ptext = merged[-1]
            if ptext.endswith(".") and re.fullmatch(r"\d+", text) and 0 < x - px < 16:
                merged[-1] = (px, ptext + text)
                continue
            if text == "-" or ptext == "-":
                merged[-1] = (px, ptext + text)
                continue
        merged.append((x, text))
    return merged


def parse_row(cells):
    cells = merge_fragments(cells)
    skip = {"Sl.", "No.", "COICOP", "Code", "Items", "Description", "National", "Rural", "Urban", "l", "n", "Nationa", "Urba"}
    if any(text in skip for _x, text in cells):
        return None
    if len(cells) == 1 and cells[0][1].isdigit() and len(cells[0][1]) <= 3:
        return None
    numbers = [(x, text) for x, text in cells if NUMBER.match(text) and x > 280]
    if len(numbers) < 3:
        return None
    national, rural, urban = numbers[-3:]
    code_cell = next(((x, text) for x, text in cells if CODE.match(text)), None)
    serial = ""
    words = []
    for x, text in cells:
        if (x, text) in (national, rural, urban):
            continue
        if code_cell and text == code_cell[1] and x == code_cell[0]:
            continue
        if not serial and re.fullmatch(r"\d{1,3}", text) and (code_cell is None or x < code_cell[0]):
            serial = text
            continue
        if text in skip:
            continue
        words.append(text)
    name = re.sub(r"\s*-\s*", "-", " ".join(words)).strip(" ,")
    if not name:
        return None
    return serial, code_cell[1] if code_cell else "", name, national[1], rural[1], urban[1]


def parse_food(path):
    reader = PdfReader(path)
    parsed = []
    for index in range(111, 115):
        tokens = tokens_of(reader.pages[index])
        for x_min, x_max in ((0, 430), (430, 900)):
            previous = None
            for y, cells in rows_from(tokens, x_min, x_max):
                row = parse_row(cells)
                if row:
                    parsed.append(row)
                    previous = (y, len(parsed) - 1)
                    continue
                if previous is None:
                    continue
                words = [text for _x, text in sorted(cells) if text not in {"l", "n"} and not NUMBER.match(text) and not CODE.match(text)]
                if not words or any(text in {"Sl.", "No.", "COICOP", "National", "Rural", "Urban"} for text in words):
                    continue
                if not 8 <= previous[0] - y <= 16:
                    continue
                extra = re.sub(r"\s*-\s*", "-", " ".join(words)).strip()
                serial, code, name, national, rural, urban = parsed[previous[1]]
                parsed[previous[1]] = (serial, code, (name + " " + extra).strip(), national, rural, urban)
    return parsed


def main():
    parsed = [(0, row) for row in parse_food(PDF)]
    print("rows", len(parsed), flush=True)
    for page, row in parsed[:25]:
        print(page, row, flush=True)
    print("--- tail", flush=True)
    for page, row in parsed[-8:]:
        print(page, row, flush=True)
    serials = [int(row[0]) for _page, row in parsed if row[0]]
    missing = [n for n in range(1, max(serials) + 1) if n not in set(serials)]
    codes = [row[1] for _page, row in parsed if row[1]]
    print("serials", len(serials), "max", max(serials), "missing", missing[:20], "dup codes", len(codes) - len(set(codes)), flush=True)
    from collections import Counter
    dup = [code for code, count in Counter(codes).items() if count > 1]
    print("dup", dup, flush=True)
    for page, row in parsed:
        if "Ice" in row[2] or row[1] in dup:
            print("duprow", page, row, flush=True)


if __name__ == "__main__":
    main()
