# -*- coding: utf-8 -*-
"""把 5 张图内嵌进研究看板（base64），生成单文件。"""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
CH = OUT / "charts"

CHARTS = [
    ("t2_quintile.png", "T2 股息利差五分位：最低 20% 的后 6–12 个月是灾难区"),
    ("t4_horizon.png", "T4 资金面：同一信号在 1M 无效、24M 胜率 74%"),
    ("t1_ic.png", "T1 名义与实际利率：符号相反，2015 后双双归零"),
    ("t5_sector.png", "T5 商品强度：对全指数几乎为零，对上游 1.7–2.3pp"),
    ("t3_scatter.png", "T3 杠杆：斜率随水平从 −0.04 翻到 +0.23"),
]


def img_block(name, cap):
    p = CH / name
    b64 = base64.b64encode(p.read_bytes()).decode()
    return ('<div class="chart"><img src="data:image/png;base64,' + b64 + '">'
            '<div class="cap">' + cap + "</div></div>")


def main():
    html = (OUT / "research_board.html").read_text(encoding="utf-8")
    blocks = "".join(img_block(n, c) for n, c in CHARTS)
    section = ("<h2>二、五张关键图</h2>" + blocks)
    marker = "<h2>二、三条已确认的规律</h2>"
    if marker in html:
        html = html.replace(marker, section + "<h2>三、三条已确认的规律</h2>")
        html = html.replace("<h2>三、待解决问题</h2>", "<h2>四、待解决问题</h2>")
        html = html.replace("<h2>四、文件索引</h2>", "<h2>五、文件索引</h2>")
    css = (".chart{background:#171b22;border:1px solid #252b35;border-radius:10px;"
           "padding:10px;margin:12px 0}"
           ".chart img{width:100%;display:block;border-radius:6px}"
           ".cap{color:#8b93a1;font-size:12px;margin-top:6px}")
    html = html.replace("</style>", css + "</style>")
    (OUT / "research_board.html").write_text(html, encoding="utf-8")
    print("written", len(html), "bytes")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()