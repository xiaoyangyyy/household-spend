import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\at_konsum.html").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
plain = re.sub(r"<style[\s\S]*?</style>", " ", plain, flags=re.I)
plain = re.sub(r"<[^>]+>", "\n", plain)
lines = [re.sub(r"\s+", " ", line).strip() for line in plain.splitlines()]
lines = [line for line in lines if len(line) > 30]
print("lines", len(lines))
for line in lines[:50]:
    print(line[:200])
