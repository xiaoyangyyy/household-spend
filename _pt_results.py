import re
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\pt_search.html").read_text(encoding="utf-8", errors="replace")
titles = re.findall(r"class='linkdestaques'[^>]*>(.*?)</a>", text)
print("titles", len(titles))
seen = set()
for title in titles:
    clean = re.sub(r"<[^>]+>", "", title)
    clean = re.sub(r"\s+", " ", clean).strip()
    if clean and clean not in seen and "See more" not in clean:
        seen.add(clean)
        print(clean[:160])
print("--- files ---")
for href in re.findall(r"href='([^']+\.(?:xlsx|xls|zip|pdf))'", text, flags=re.I):
    print(href[:200])
print("years", set(re.findall(r"20[0-2][0-9]", text)))
