# 多天平判断系统（macro-scale）

每日看板：**https://wyc186.github.io/macro-scale-board/kb.html**（根地址 https://wyc186.github.io/macro-scale-board/ 自动跳转）

## 目录

- `kb.html` — 多天平看板（概览、六架天平 T1–T6 明细、结论与待解）
- `index.html` — 根地址跳转页
- `macro-scale/RULES_v1.md` — 规则
- `macro-scale/CHANGELOG.md` — 变更记录
- `macro-scale/src/` — 取数、打分、预测、看板生成脚本（`morning.py` / `nightly.py` 为入口）
- `macro-scale/outputs/` — 快照、预测、评分、数据自检等输出

## 更新流程

- 09:30 `python morning.py`（补数据 → 快照 → 重建看板 → 数据自检 → 发布）
- 20:00 `python nightly.py`（刷新六架快照 → 预测 → 重建看板 → 发布）

看板由 `refresh_board.py` 从当前数据重建，构建完成后自动推送到本仓库。
