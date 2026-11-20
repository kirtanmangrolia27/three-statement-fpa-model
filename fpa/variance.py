"""Budget vs actual: revenue price / volume / mix variance and cost variances (FP&A month-end style)."""
import pandas as pd


def price_volume_mix(bva: dict) -> dict:
    p = pd.DataFrame(bva["products"]).T
    bud_units_total, act_units_total = p["budget_units"].sum(), p["actual_units"].sum()
    bud_rev = (p["budget_units"] * p["budget_price"]).sum()
    act_rev = (p["actual_units"] * p["actual_price"]).sum()
    bud_avg_price = bud_rev / bud_units_total
    # volume: change in total units at budget average price
    volume = (act_units_total - bud_units_total) * bud_avg_price
    # mix: shift in product mix at budget prices (actual total units)
    mix = ((p["actual_units"] / act_units_total - p["budget_units"] / bud_units_total) * act_units_total * p["budget_price"]).sum()
    # price: actual units at the actual-vs-budget price change
    price = (p["actual_units"] * (p["actual_price"] - p["budget_price"])).sum()
    rev = {"Budget revenue": bud_rev, "Volume variance": volume, "Mix variance": mix, "Price variance": price,
           "Actual revenue": act_rev}
    bud_cogs = (p["budget_units"] * p["budget_unit_cost"]).sum()
    flex_cogs = (p["actual_units"] * p["budget_unit_cost"]).sum()          # budget cost at actual volume
    act_cogs = (p["actual_units"] * p["actual_unit_cost"]).sum()
    cost = {"Budget COGS": bud_cogs, "Volume-driven COGS change": flex_cogs - bud_cogs,
            "Unit cost variance (unfavorable +)": act_cogs - flex_cogs, "Actual COGS": act_cogs}
    by_product = p.assign(budget_revenue=p["budget_units"] * p["budget_price"], actual_revenue=p["actual_units"] * p["actual_price"],
                          budget_gross_profit=p["budget_units"] * (p["budget_price"] - p["budget_unit_cost"]),
                          actual_gross_profit=p["actual_units"] * (p["actual_price"] - p["actual_unit_cost"]))
    opex = pd.DataFrame(bva["opex"]).T.assign(variance=lambda x: x["actual"] - x["budget"])
    gp_b, gp_a = bud_rev - bud_cogs, act_rev - act_cogs
    ebitda = {"Budget EBITDA": gp_b - opex["budget"].sum(), "Actual EBITDA": gp_a - opex["actual"].sum()}
    return {"revenue_bridge": rev, "cost_bridge": cost, "by_product": by_product, "opex": opex, "ebitda": ebitda}
