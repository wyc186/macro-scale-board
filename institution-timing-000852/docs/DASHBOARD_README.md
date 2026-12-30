# 工程复刻看板 · 中证1000估值温度 × ZW多态趋势

> 打开 `dashboard.html`。单文件、离线、无需服务器；ECharts 已内联，无外链。

## 这是什么

把机构 HTML 里的 1,677 天快照数据（`ruizeng_D.json`）做成可交互的工程看板：

- **最新信号**：估值温度 24.7 → wv 30% → E=0 → 最终目标仓位 0%。
- **时点探针**：拖动任意一天，看当日温度 / z / E / wv / w / wa / 净值。
- **三张主图**：净值与回撤、仓位阶梯 wv/w/wa、z（1.2/−1.7 滞回）与温度。
- **规则与复现**：披露 / 推断 / 未知三层分开。
- **回测体检**：7 条净值、同平均仓位基准、分年分段、MA60 替代、原始敏感性表。
- **参数实验室**：浏览器内实时重算 — 趋势开关 ZW / 沪深300 MA60 / 纯估值；趋势调整 Δ=10~50pp；即时显示累计/年化/波动/回撤/夏普，相对原版年化差。
- **前 10 交易日**：日期、当日涨幅、对数贡献、当日实际权重、删掉前 N 天后的年化。
- **调仓记录**：24 笔（16 趋势 + 8 估值）。
- **数据校验**：w 公式 1677/1677、净值最大日偏差 0.013pp、lag=1、当前空仓 93 日、a~h/z 未披露。

## 文件

| 文件 | 作用 |
|---|---|
| `dashboard.html` | 最终看板（约 1.25 MB，单文件，直接双击打开） |
| `dashboard_template.html` | 前端模板（CSS/JS/HTML），含 `/*__PAYLOAD__*/` 与 `/*__ECHARTS__*/` 占位 |
| `build_dashboard.py` | 数据 → 校验/派生 → 模板 → `dashboard.html` |
| `ruizeng_D.json` | 从原机构 HTML 的 `const D` 原样提取 |
| `vendor/echarts.min.js` | ECharts 5.4.3（离线） |
| `verify.py` / `top10_days.py` / `build_figs.py` | 与报告配套的复算 |
| `dashboard_preview.png` | 顶部预览截图（1440px） |

## 重跑

```powershell
cd research\institution-timing-000852
python build_dashboard.py
```

`build_dashboard.py` 需要同目录的 `ruizeng_D.json`、`dashboard_template.html`、`vendor/echarts.min.js`，以及工作区里的
`research/macro-scale/data/raw/index/sh000300_full.pkl`（仅用于 MA60 替代用 close，和“z 的复算”无关）。

## 数据与时点：全部按原看板的定义

- t 日收盘：`temp[t]`、`z[t]` → `wv[t]`、`E[t]`。
- t 日目标：`w[t] = clip(wv[t] + Δ×(2E[t−1]−1), 0, 100)`（Δ=30）。
- t 日收益：用 `wa[t]`（漂移后的实际权重）；`wa[t]` 在换仓日仍是调仓前权重（原看板约定）。
- 回测：起点 2020-01-06，`w[0]=20`，6.9 年，年化按 243 天，rf=2%。

`build_dashboard.py` 里做了与 `verify.py` 相同的核验（`w` 公式 1677/1677 通过、净值复算 0.013pp、24 笔调仓）。
前端不重新计算原始温度/z；它读的是原看板 D 里的状态序列。

## 参数实验室的诚实边界

- 「原版（Δ=30, ZW）」用原看板 `nav` 与 official metrics；其他组合在浏览器内用同一套漂移模拟重算。
- 模拟公式：`target=clip(wv + Δ×(2E−1), 0, 100)`；当前权重 post 每天先吃 `R/G` 收益，再漂移；`|target−prev| > 0.01` 时在收盘换到目标。
- 和原看板末位小数会有 ±0.01 的差异；`纯估值` 直接用 `navV` 原序列。
- `MA60` 用缓存 `sh000300_full.pkl` 对齐后的 300 日收盘价计算：E_MA60[i] = close[i−1] > mean(close[i−60:i])。
- 这些是「一次替代测试」，不是完整稳健性研究；不构成投资建议。

## QA 已做

- Node `--check`：内联 JS 语法通过。
- Edge headless 1440×2700 与 1440×9500：截图核对首屏、三张图、所有表格。
- 注入测试：时点探针 `value=300 → date 2021-04-02 / 温度 43.8`；参数实验室切 MA60 + Δ20 → 实时指标变化（累计 215.0% / 年化 18.10% / MDD −9.22% / Sharpe 1.671）。

## 不做什么

- 不自动更新：没有原始 PE/PB、换手率、锐增/贯金净值接口，且 a~h、z 公式未披露。
- 不把「推断的阶梯」伪装成 a~h 原文；`未知` 已用橙色标签标出。
- 不把原看板的收益当作承诺：所有超额/集中度问题留在「回测体检」里。
