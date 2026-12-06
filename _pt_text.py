import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\pt_home.html").read_text(encoding="utf-8", errors="replace")
print("len", len(text), "despes", text.lower().count("despes"), "famil", text.lower().count("famil"))
plain = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
plain = re.sub(r"<[^>]+>", "\n", plain)
lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
lines = [line for line in lines if len(line) > 40]
print("lines", len(lines))
for line in lines[:30]:
    print(line[:180])
