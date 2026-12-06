import re
from pathlib import Path
for path in (r"D:\555\household-spend\_probe\fr_search.html", r"D:\555\household-spend\_probe\hr_home.html"):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    print("==", path, "len", len(text))
    plain = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    plain = re.sub(r"<[^>]+>", "\n", plain)
    lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
    hits = [line for line in lines if len(line) > 25]
    print("text lines", len(hits))
    for line in hits[:25]:
        print(line[:180])
    print()
