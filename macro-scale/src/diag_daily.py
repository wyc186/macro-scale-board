import pandas as pd
from pathlib import Path
RAW = Path("../data/raw/polymarket")
d = pd.read_pickle(RAW / "daily.pkl")
print(type(d))
print(d.shape if hasattr(d, "shape") else "")
print(d.columns.tolist() if hasattr(d, "columns") else "")
print(d.tail(6).to_string()[:800])