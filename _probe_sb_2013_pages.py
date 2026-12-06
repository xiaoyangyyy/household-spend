# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sb_hies2013.pdf")
want = ("Table 5:", "Table 6:", "Table 13:", "Table 14:", "APPENDIX 2")
seen = set()
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    hits = [name for name in want if name in text]
    if not hits:
        continue
    key = tuple(hits)
    if key in seen and "Table 6:" not in hits and "APPENDIX 2" not in hits:
        continue
    seen.add(key)
    print("PAGE", index + 1, hits, flush=True)
    print(text[:2200], flush=True)
    print("====", flush=True)
