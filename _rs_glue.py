import pymupdf
doc = pymupdf.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
needles = ("Бицикл", "авионом", "Ветеринарске", "Опрема за стан")
for i, page in enumerate(doc):
    words = page.get_text("words")
    hits = [w for w in words if any(n in w[4] for n in needles)]
    if not hits:
        continue
    ys = {round(w[1]) for w in hits}
    print("page", i + 1, "ys", sorted(ys)[:8])
    for y in sorted(ys):
        row = [(round(w[0]), w[4]) for w in words if abs(w[1] - y) < 8 and w[1] < 740]
        row.sort()
        print(" ", y, row)
