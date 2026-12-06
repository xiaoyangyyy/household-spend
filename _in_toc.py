from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
for i in range(0, 12):
    text = reader.pages[i].extract_text() or ""
    if "Table" in text or "Statement" in text or "CONTENTS" in text.upper():
        print("---", i + 1)
        print(text[:1800])
        print("====")
