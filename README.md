# Three-Statement Model + FP&A Variance Analysis

A driver-based, fully linked income statement / balance sheet / cash flow model for an illustrative $1.5bn consumer-products company, run under Base / Upside / Downside scenarios, plus a budget-vs-actual price-volume-mix analysis.

```bash
pip install -r requirements.txt
python run.py     # writes output/three_statement_model.xlsx, output/scenarios.png, output/revenue_bridge.png
pytest -q         # 5 tests
```

## Model
- **Drivers:** revenue growth, gross margin, SG&A and R&D % of revenue, capex % of revenue, DSO / DIO / DPO, accrued liabilities %, dividend payout, buybacks.
- **Links:** net income → retained earnings and cash from operations; working capital days → receivables, inventory, payables → CFO; capex less depreciation → PP&E; term-debt amortization, dividends, buybacks, revolver → CFF; net cash flow → balance-sheet cash.
- **Revolver** draws automatically to keep $75mm minimum cash and is repaid first from excess cash. Interest on opening balances (no circularity).
- **Checks** (tested): balance sheet balances every year in every scenario, cash flow ties to the change in cash, equity rolls forward.
- **Ratios:** margins, FCF and FCF conversion, net debt / EBITDA, interest coverage, ROE, cash conversion cycle.

## Results
| 2030 | Base | Upside | Downside |
|---|---|---|---|
| Revenue | $1,900mm | $2,166mm | $1,439mm |
| EBITDA | $304mm | $379mm | $173mm |
| Cumulative 5-yr FCF | $558mm | $688mm | $216mm |
| Peak revolver draw | 0 | 0 | $41mm |
| Net debt / EBITDA (2026 → 2030) | 1.2x → 0.4x | 0.9x → 0.3x | 2.7x → 1.1x |
| Min interest coverage | 5.8x | 7.0x | 2.5x |

The downside (−8% revenue, margin compression, slower collections and heavier inventory) forces a revolver draw in year 1 even with buybacks cut to zero, which is the liquidity point a treasury or FP&A team would flag.

**Budget vs actual (FY2025):** revenue $1,474.6mm vs $1,460.0mm budget. Volume +$107.6mm, mix −$77.6mm (customers traded down from Premium to Value), price −$15.4mm. Unit costs ran $9.5mm over and SG&A $11mm over, so EBITDA came in at $197.7mm vs $226.0mm budget despite beating on revenue.
