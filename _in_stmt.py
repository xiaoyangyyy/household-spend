from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Statement" in text and ("MPCE" in text or "item group" in text.lower()):
        head = " ".join(text.split()[:28])
        print(i + 1, head)
