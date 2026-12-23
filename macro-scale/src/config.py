# -*- coding: utf-8 -*-
"""全局参数。改这里的任何数字 = 升规则版本号（见 CHANGELOG.md）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CACHE = ROOT / "data" / "cache"
OUT = ROOT / "outputs"
for d in (RAW, CACHE, OUT, RAW / "futures", RAW / "index", RAW / "etf_px", RAW / "etf_shares"):
    d.mkdir(parents=True, exist_ok=True)

# ---- 全局口径（RULES §1）----
PCT_WINDOW = 1250          # 5 年交易日
PCT_MIN_N = 250            # 低于此不计分
DIR_THRESHOLD = 0.34       # |T| >= 0.34 定方向
STALE_DAYS = 45            # 自然日

# ---- T5 商品池（固定 21，不随行情增删；RULES 原写"20"为笔误，v1.2.2 更正）----
COMMODITY_POOL = [
    "RB0", "I0", "HC0", "JM0", "J0",          # 黑色
    "CU0", "AL0", "ZN0", "NI0",                # 有色
    "AU0", "AG0",                              # 贵金属
    "SC0", "TA0", "MA0", "PP0", "L0", "V0", "RU0",   # 能化
    "M0", "Y0", "P0",                          # 农产品
]

# ---- T4 指数 ----
IDX = {"hs300": "sh000300", "zz500": "sh000905", "zz1000": "sh000852"}
STYLE_ETFS = {"dividend": "510880", "star50": "588000"}

# ---- T4 ETF 池：沪市股票型，按 AUM 取前 N（bootstrap 时确定，写死）----
ETF_POOL = None   # 由 fetch.ensure_etf_pool() 写入 etf_pool.json
ETF_POOL_N = 60

# ---- T2 ----
PE_INDEX = "沪深300"
EPS_YOY_UP = 8.0      # %
EPS_YOY_DOWN = -2.0   # %
