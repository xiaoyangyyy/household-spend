from pathlib import Path
from pypdf import PdfReader
p = Path(r"D:\555\household-spend\_probe\rs_2025.pdf")
print("tail", p.read_bytes()[-8:])
reader = PdfReader(str(p))
print("pages", len(reader.pages))
for i, page in enumerate(reader.pages[:4]):
    text = page.extract_text() or ""
    print("--- page", i + 1, len(text))
    print(text[:900])
