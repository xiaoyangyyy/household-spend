# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2021.pdf")
needles = (
    "Table 1.",
    "Table 8.",
    "Table 9.",
    "Table 16.",
    "Table 17",
    "Table 35.",
    "Table 36.",
    "Table 39.",
)
found = {needle: [] for needle in needles}
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for needle in needles:
        if needle in text:
            found[needle].append(index)
print({key: values[:6] for key, values in found.items()}, flush=True)
for needle in ("Table 8.", "Table 16.", "Table 35.", "Table 1."):
    indexes = found[needle]
    if not indexes:
        continue
    index = indexes[-1]
    text = reader.pages[index].extract_text() or ""
    path = rf"D:\555\household-spend\_probe\to2021_{index}.txt"
    open(path, "w", encoding="utf-8").write(text)
    print("WROTE", index, needle, len(text), flush=True)
