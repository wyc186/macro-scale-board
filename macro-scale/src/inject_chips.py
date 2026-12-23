import sys, json, re, glob
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
html = (OUT / "kb.html").read_text(encoding="utf-8")
cards = json.loads(re.search(r"window\.__CARDS__ = (\{.*?\});\r?\n", html, re.S).group(1))
snap = json.loads(Path(sorted(glob.glob(str(OUT / "snapshot_*.json")))[-1]).read_text(encoding="utf-8"))
by = {b["id"]: b for b in snap["balances"]}
n = 0
for k in ["T3", "T5", "T4", "T4", "T6"]:
    b = by.get(k)
    if not b or k not in cards or "tchip" in cards[k]:
        continue
    s = b["score"]
    c = "#b4513c" if s <= -0.10 else ("#1f7a4d" if s >= 0.10 else "#6b7480")
    chip = '<span class="tchip" style="color:%s;font-weight:700">T %+.2f</span> ｜ ' % (c, s)
    cards[k] = cards[k].replace('<div class="csub">', '<div class="csub">' + chip, 1)
    n += 1
s0 = html.index("<script>"); s1 = html.index("</script>")
new = (html[:s0] + "<script>\nwindow.__SERIES__ = " + (OUT / "kp" / "series.json").read_text(encoding="utf-8").strip()
       + ";\nwindow.__CARDS__ = " + json.dumps(cards, ensure_ascii=False) + ";\n"
       + Path(__file__).with_name("_interactive.js").read_text(encoding="utf-8") + "\n</script>" + html[s1 + 9:])
(OUT / "kb.html").write_text(new, encoding="utf-8")
print("chips added:", n)