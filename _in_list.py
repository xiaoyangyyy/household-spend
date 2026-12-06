from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
print(reader.pages[78].extract_text())
print("==== PAGE 80 HEAD")
print((reader.pages[79].extract_text() or "")[:400])
