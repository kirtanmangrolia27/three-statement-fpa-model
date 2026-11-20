"""Three-statement model under three scenarios + budget-vs-actual variance analysis.   python run.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from fpa.model import load, build
from fpa.variance import price_volume_mix

cfg = load("config/company.json")
res = {s: build(cfg, s) for s in cfg["scenarios"]}
for s, r in res.items():
    assert r["balance"].loc["Balance check (should be 0)"].abs().max() < 1e-6, f"{s} does not balance"
base = res["Base"]
print(cfg["company"] + "\n\nBase case income statement\n" + base["income"].round(1).to_string())
print("\nBase case balance sheet\n" + base["balance"].round(1).to_string())
print("\nBase case cash flow\n" + base["cashflow"].round(1).to_string())
last = str(cfg["base_year"] + cfg["years"])
first = str(cfg["base_year"] + 1)
sc = pd.DataFrame({s: {f"Revenue {last}": r["income"].loc["Revenue", last], f"EBITDA {last}": r["income"].loc["EBITDA", last],
                       "Cumulative FCF": r["ratios"].loc["Free cash flow"].sum(), f"Ending cash {last}": r["balance"].loc["cash", last],
                       "Peak revolver draw": r["ratios"].loc["Revolver drawn"].max(),
                       f"Net debt / EBITDA {first}": r["ratios"].loc["Net debt / EBITDA", first],
                       f"Net debt / EBITDA {last}": r["ratios"].loc["Net debt / EBITDA", last],
                       f"Min interest coverage": r["ratios"].loc["Interest coverage (EBIT / interest)"].min()}
                   for s, r in res.items()})
print("\nScenario comparison\n" + sc.round(2).to_string())

bva = load("config/budget_vs_actual.json")
v = price_volume_mix(bva)
print(f"\nBudget vs actual {bva['period']}: revenue bridge")
for k, x in v["revenue_bridge"].items():
    print(f"  {k:26s} {x:9.1f}")
print("COGS bridge")
for k, x in v["cost_bridge"].items():
    print(f"  {k:36s} {x:9.1f}")
print("Opex\n" + v["opex"].to_string())
print(f"EBITDA: budget {v['ebitda']['Budget EBITDA']:.1f} vs actual {v['ebitda']['Actual EBITDA']:.1f}")

with pd.ExcelWriter("output/three_statement_model.xlsx", engine="openpyxl") as xw:
    sc.to_excel(xw, sheet_name="Scenario summary")
    for s, r in res.items():
        for k in ["income", "balance", "cashflow", "ratios"]:
            r[k].to_excel(xw, sheet_name=f"{s} {k}"[:31])
    pd.Series(v["revenue_bridge"]).to_frame("$mm").to_excel(xw, sheet_name="BvA revenue bridge")
    pd.Series(v["cost_bridge"]).to_frame("$mm").to_excel(xw, sheet_name="BvA COGS bridge")
    v["by_product"].to_excel(xw, sheet_name="BvA by product"); v["opex"].to_excel(xw, sheet_name="BvA opex")
    for ws in xw.book.worksheets:
        ws.column_dimensions["A"].width = 38
        for row in ws.iter_rows(min_row=2):
            for c in row[1:]:
                if isinstance(c.value, float):
                    c.number_format = '#,##0.0;(#,##0.0)'

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for s, r in res.items():
    ax[0].plot(r["income"].columns, r["income"].loc["EBITDA"], "o-", label=s)
    ax[1].plot(r["balance"].columns, r["balance"].loc["cash"] - r["balance"].loc["revolver"], "o-", label=s)
ax[0].set_title("EBITDA by scenario ($mm)"); ax[1].set_title("Cash net of revolver ($mm)"); ax[0].legend()
b = v["revenue_bridge"]; labels = list(b); vals = list(b.values())
fig.tight_layout(); fig.savefig("output/scenarios.png", dpi=150)
fig2, ax2 = plt.subplots(figsize=(7, 3.5))
cum = vals[0]; ax2.bar(0, vals[0], color="#1F3864")
for i, x in enumerate(vals[1:-1], 1):
    ax2.bar(i, x, bottom=cum if x >= 0 else cum + x, color="#548235" if x >= 0 else "#C00000"); cum += x
ax2.bar(len(vals) - 1, vals[-1], color="#1F3864"); ax2.set_xticks(range(len(vals)), labels, fontsize=8)
ax2.set_ylim(min(vals[0], vals[-1]) * 0.95, max(vals[0], vals[-1]) * 1.03); ax2.set_title(f"Revenue bridge, budget to actual ({bva['period']}, $mm)")
fig2.tight_layout(); fig2.savefig("output/revenue_bridge.png", dpi=150)
print("\nWrote output/three_statement_model.xlsx, output/scenarios.png, output/revenue_bridge.png")
