# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
for f in Path('.').glob('*.py'):
    if f.name.startswith('_'):
        continue
    t = f.read_text(encoding='utf-8'); o = t
    t = t.replace('不进共振度', '进共振度').replace('不进共振', '进共振')
    t = t.replace('不参与共振度', '参与共振度').replace('不参与共振', '参与共振')
    if t != o:
        f.write_text(t, encoding='utf-8')

p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
s = s.replace('六架天平各自回答一个问题；只有 T3 进 A股方向共振。其余为配置/数据/闸门/交易层。',
              '六架天平全部进共振（2026-12-18 用户定）：R/D 按六架加权。配置/数据/交易层属性仍注明。')
s = s.replace('每一架都在回答一个不同的问题；「有意义」不等于「都进共振」',
              '每一架都在回答一个不同的问题；六架全部进共振（2026-12-18）')
s = s.replace('"用法"', '"用法（全部进共振）"')
s = s.replace('"方向票 · 进共振度的 A股方向"', '"方向票 · 进共振度"')
s = s.replace('"商品看板 · 进共振度"', '"商品看板 · 进共振度"')
s = s.replace('"数据层 · 进共振度（不评分）"', '"数据层 · 进共振度"')
s = s.replace('"风险闸门（direction 层）"', '"风险闸门 · 进共振度"')
s = s.replace('"交易层 · 独立 · 进共振度"', '"交易层 · 独立预测 · 进共振度"')
s = s.replace('"配置层（allocation）· 进共振度"', '"配置层（allocation）· 进共振度"')
p.write_text(s, encoding='utf-8')

p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
s = s.replace('T5 只作商品看板，进共振度。', 'T5 商品天平：2026-12-18 起进共振度。')
s = s.replace('T4 只作数据展示，进共振度。', 'T4 资金面：2026-12-18 起进共振度。')
s = s.replace('交易层信号，<b>进 A股共振度</b>', '交易层信号；<b>2026-12-18 起进共振度</b>')
s = s.replace('只服务美股/黄金/加密，进 A股共振', '只服务美股/黄金/加密；2026-12-18 起计入共振')
s = s.replace('全球定价（独立 · 交易层）', '全球定价（交易层 · 含独立预测）')
s = s.replace('独立预测（盘口 -> 预测，进 A股共振）', '独立预测（盘口 → 预测）')
p.write_text(s, encoding='utf-8')

p = Path('pm_t6.py'); s = p.read_text(encoding='utf-8')
s = s.replace('定位：**交易层信号，进 A股共振度**。', '定位：交易层信号；2026-12-18 起进共振度（用户定）。')
s = s.replace('交易层信号，进 A股共振度：对次日上证命中 47.9%、corr -0.046', '交易层信号（2026-12-18 起进共振度）；对次日上证命中 47.9%、corr -0.046（旧检测）')
s = s.replace('"name": "全球定价（独立 · 交易层）"', '"name": "全球定价（交易层）"')
p.write_text(s, encoding='utf-8')

p = Path('dashboard.py'); s = p.read_text(encoding='utf-8')
s = s.replace('独立不参与共振', '2026-12-18 起参与共振')
p.write_text(s, encoding='utf-8')
p = Path('report.py'); s = p.read_text(encoding='utf-8')
s = s.replace('T6 全球定价（独立，不参与共振度）', 'T6 全球定价（2026-12-18 起进共振度）')
p.write_text(s, encoding='utf-8')
p = Path('export_t4.py'); s = p.read_text(encoding='utf-8')
s = s.replace('（数据展示，不进打分）', '（2026-12-18 起进共振）')
p.write_text(s, encoding='utf-8')
print('texts updated')
