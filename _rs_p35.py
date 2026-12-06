from pypdf import PdfReader
reader = PdfReader(r"D:\555\household-spend\_probe\rs_2025.pdf")
text = reader.pages[34].extract_text() or ""
print(text)
