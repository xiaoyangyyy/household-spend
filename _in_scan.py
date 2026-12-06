from pypdf import PdfReader
from pathlib import Path

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
print("pages", len(reader.pages), flush=True)
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 3.5" in text or "TABLE 3.5" in text:
        print("--- page", i + 1, flush=True)
        print(text[:2500])
        print("===== END", flush=True)
