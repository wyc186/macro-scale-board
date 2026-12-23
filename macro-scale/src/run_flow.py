import fetch
n = fetch.fetch_etf_prices()
print("refetched", n)
flow = fetch.build_etf_flow()
print(flow.tail(5).round(3).to_string())
print("rows", len(flow), "first", flow.index[0].date(), "last", flow.index[-1].date())
