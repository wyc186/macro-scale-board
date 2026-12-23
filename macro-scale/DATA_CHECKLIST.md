# 数据更新检查清单（2026-12-17 建立）

> 每天 20:00 `nightly.py` 会自动跑 `data_check.py`，结果写进 `outputs/kp/data_check.json`，
> 看板「结论与待解」置顶显示过期项。任何源超过「允许滞后」就标 STALE / MISSING。
> 手动检查：`cd research/macro-scale/src && python data_check.py`

## 一、日频（每交易日）

| 数据 | 文件 | 允许滞后 | 谁用 | 更新方式 |
|---|---|---|---|---|
| A股指数（上证/沪深300/中证500/1000/红利/科创50） | cache/index.pkl | 4 天 | T1 / T2 / T5 / drill | fetch.py index |
| 债券收益率（中债10Y/2Y、美债10Y/2Y） | cache/bonds.pkl | 4 天 | T1 | fetch.py bonds |
| 美元指数 | cache/dxy.pkl | 5 天 | T1 | fetch.py dxy |
| 两融（融资余额/买入/融券） | cache/margin.pkl | 5 天 | T2 | fetch.py margin |
| 商品期货 21 品种 | cache/futures.pkl | 5 天 | T3 | fetch.py futures |
| 估值 PE | cache/pe300.pkl | 5 天 | T5 | fetch.py pe |
| 全A中位 PB | cache/all_pb.pkl | 5 天 | T5 | fetch.py pb |
| ETF 份额/净流入 | cache/etf_flow.pkl | 5 天 | T4 | fetch.py etf |
| 涨跌宽度 | raw/width.pkl | 5 天 | T2 | fetch.py width |
| 股息率（上证A股等） | raw/gxl*.pkl | 5 天 | T5 | gxl.py（akshare） |
| 标普500（US_INX） | raw/index/US_INX.pkl | 5 天 | T6 / drill | **drill.us_close() 自动刷新** |
| KP 商品情绪（原始 JSON） | raw/kp_sent/panel.pkl | 5 天 | T3 | fetch_kp.py（cookie） |
| T6 盘口记录 | hyperliquid/signals_history.csv | 3 天 | T6 交易 | trade_signals.py |
| T6 对账 | hyperliquid/outcomes.csv | 5 天 | T6 | record_outcomes.py |
| 日度预测 | outputs/drill_forecasts.csv | 3 天 | drill | drill.py |
| 日度记分 | outputs/drill_scores.csv | 5 天 | drill | drill.py score |

## 二、月频（每月）

| 数据 | 文件 | 允许滞后 | 谁用 | 状态 |
|---|---|---|---|---|
| 基金新发（3月滚动） | cache/newfund.pkl | 40 天 | T4 | 正常 |
| CPI 同比 | raw/cpi_yoy.pkl | 60 天 | T1 实际利率图 | **东财 datacenter（2026-12-18 起），最新 2026-11** |
| PPI 同比 | raw/ppi_yoy.pkl | 60 天 | 参考 | **东财 datacenter（2026-12-18 起），最新 2026-11** |
| 巴西/贸易差额 | raw/trade_balance.pkl | — | 已停用（T3 换 KP） | N/A |
| 美国消费 | raw/us_cons.pkl | — | 已停用（T3 换 KP） | N/A |

## 三、周/事件

| 数据 | 说明 |
|---|---|
| KP cookie（research/kp_site/session.json） | 30 天内 OK；过期 → `fetch_kp.py` 报错，T3 沿用缓存 |
| 外部归因 | 手工：每次 T3 给出信号后查源并写进看板（海外来源优先） |

## 四、规则

1. **没有自动更新的一律视为过期**：任何新数据源必须写进 `data_check.py` 的 SPECS 才允许进模型。
2. **过期项 → 看板「结论与待解」置顶**，不允许只改日期不改内容。
3. **改编号/口径时同步**：数据、脚本、看板、规则、定时任务五处一起改（2026-12-17 的 T1–T6 重编号就是例子）。
4. 每周至少一次人工看一眼 `data_check.py` 的输出（周五体检）。

## 五、已知停更 / 修复记录

- **CPI / PPI（2026-12-18 修复）**：akshare 的 `macro_china_cpi_yearly`/`macro_china_ppi_yearly` 止于 2025-08，但**东财 datacenter API 有数据**（`RPT_ECONOMY_CPI` / `RPT_ECONOMY_PPI`，最新 2026-11，CPI +0.6%、PPI +5.3%）。
  已写入 `fetch.py fetch_macro()`，并入 `fetch.py all`；月度允许滞后改 60 天。
- 目前 23 项全部 OK（0 异常）。