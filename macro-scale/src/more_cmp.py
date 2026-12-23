import sys
sys.path.insert(0,".")
import numpy as np
from binary_vs_perp import binary_stats, btc_perp, FEE_PERP
print(f"{'资产':6s}{'n':>5s}{'二元均值':>9s}{'二元std':>9s}{'二元t':>7s}{'二元EV/std':>10s}")
for a in ["BTC","SPX","GOLD"]:
    b=binary_stats(a)
    r=b.ret_binary.values*100
    t=r.mean()/(r.std()/np.sqrt(len(r)))
    print(f"{a:6s}{len(r):5d}{r.mean():8.1f}%{r.std():9.1f}{t:7.2f}{r.mean()/r.std():10.3f}")
rp=btc_perp()*100
rp=rp-FEE_PERP*100
t=rp.mean()/(rp.std()/np.sqrt(len(rp)))
print(f"{'BTC永续':6s}{len(rp):5d}{rp.mean():7.3f}%{rp.std():9.2f}{t:7.2f}{rp.mean()/rp.std():10.3f}")
