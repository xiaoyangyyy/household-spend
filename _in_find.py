from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "list of tables" in low or "list of statements" in low or "\nrice\n" in low or " rice " in low and "wheat" in low:
        print(i + 1, text[:300].replace("\n", " | "))
        print("---")
