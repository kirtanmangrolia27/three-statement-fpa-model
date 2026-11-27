# Three-Statement Model + FP&A Variance Analysis

A driver-based, fully linked income statement, balance sheet and cash flow model for an illustrative $1.5bn consumer-products company. It runs Base, Upside and Downside scenarios and includes a budget-vs-actual price/volume/mix variance bridge.

## Why it matters
The linked three-statement model is the foundation of corporate finance work in banking, FP&A, credit and equity research. Every valuation, LBO and covenant test sits on top of one. FP&A teams also need to explain *why* actual results missed budget. The price/volume/mix bridge in this project is how that explanation is usually presented to management.

## Key results
All inputs are illustrative (`config/`), not a real company. Figures in $mm.

| 2030 | Base | Upside | Downside |
|---|---|---|---|
| Revenue | 1,899.8 | 2,165.7 | 1,438.7 |
| EBITDA | 304.0 | 379.0 | 172.6 |
| Cumulative 5-yr free cash flow | 558.2 | 687.9 | 216.2 |
| Peak revolver draw | 0 | 0 | 40.8 |
| Net debt / EBITDA, 2026 → 2030 | 1.18x → 0.37x | 0.93x → 0.29x | 2.65x → 1.10x |
| Minimum interest coverage | 5.8x | 7.0x | 2.5x |

- **The balance sheet balances in every year of every scenario** (balance check = 0.0). Tests enforce this.
- **Base case:** net income grows from $108.6mm (2026) to $163.9mm (2030). Term debt amortizes from $450mm to $225mm while the company pays dividends and buys back $130mm of stock.
- **Downside:** lower revenue, compressed margins, slower collections and heavier inventory force a $40.8mm revolver draw, even with buybacks cut. That is the liquidity point a treasury team would flag.
- **Budget vs actual (FY2025):** revenue came in at $1,474.6mm vs a $1,460.0mm budget. Volume added +$107.6mm, mix cost −$77.6mm (customers traded down to cheaper products) and price cost −$15.4mm. Unit costs ran $9.5mm over and SG&A $11mm over, so **EBITDA was $197.7mm vs $226.0mm budget despite beating on revenue**.

![Scenario EBITDA and cash](output/scenarios.png)
![Budget-to-actual revenue bridge](output/revenue_bridge.png)

## Methodology
- **Drivers:** revenue growth, gross margin, SG&A and R&D as % of revenue, capex as % of revenue, DSO / DIO / DPO, accrued liabilities %, dividend payout and buybacks.
- **Links:** net income flows to retained earnings and cash from operations. Working-capital days drive receivables, inventory and payables, and therefore CFO. Capex less depreciation rolls PP&E. Term-debt amortization, dividends, buybacks and the revolver make up CFF. Net cash flow updates balance-sheet cash.
- **Revolver:** draws automatically to keep a $75mm minimum cash balance and is repaid first from excess cash. Interest is charged on opening balances, which avoids a circular reference.
- **Ratios:** margins, FCF and FCF conversion, net debt / EBITDA, interest coverage, ROE and the cash conversion cycle.
- **Variance analysis:** revenue variance is split into volume (total units vs budget at budget mix and price), mix (shift between product lines at budget price) and price. COGS variance is split into volume-driven and unit-cost effects. Opex is compared line by line.

## Project structure
```
run.py             runs all scenarios and the variance analysis; writes Excel and charts
fpa/               model engine, scenarios, ratio analysis, price/volume/mix bridge
config/            illustrative drivers, opening balance sheet, budget and actuals
tests/test_fpa.py  balance sheet balances, cash ties, equity rolls forward, bridge sums
output/            three_statement_model.xlsx, scenarios.png, revenue_bridge.png
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py     # writes output/three_statement_model.xlsx, scenarios.png, revenue_bridge.png
pytest -q         # 5 tests
```

## Tech stack
Python 3.11+, pandas, matplotlib, openpyxl.

## Limitations and next steps
- The company and its inputs are illustrative. The model is annual, with no quarterly or monthly seasonality.
- Interest is charged on opening balances. This is simpler than the average-balance method, but it slightly understates interest when debt changes a lot within a year.
- Next steps: load a real company's 10-K as the opening balance sheet, add a monthly 13-week cash forecast, and add covenant tests.
