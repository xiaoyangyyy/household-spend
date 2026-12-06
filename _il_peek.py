from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\il_t01.pdf")
print("pages", len(reader.pages), flush=True)
print(reader.pages[0].extract_text()[:1500])
