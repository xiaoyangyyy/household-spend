import fitz
doc = fitz.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
for i in range(16, 75):
    page = doc[i]
    words = page.get_text("words")
    head = " ".join(w[4] for w in words if w[1] < 80)[:160]
    print(f"{i+1:3} {head}")
