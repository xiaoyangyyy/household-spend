from pypdf import PdfReader
reader = PdfReader(r"D:\555\household-spend\_probe\rs_2025.pdf")
text = reader.pages[34].extract_text(extraction_mode="layout") or ""
for line in text.splitlines():
    if "109787" in line or "40169" in line or "Храна и без" in line or "укупно" in line:
        print(repr(line[:240]))
