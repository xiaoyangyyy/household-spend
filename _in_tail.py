from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
text = reader.pages[87].extract_text() or ""
lines = text.splitlines()
for line in lines[:25]:
    if line.strip():
        print(repr(line.strip()[:120]))
