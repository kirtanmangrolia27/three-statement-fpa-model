import copy
from fpa.model import load, build
from fpa.variance import price_volume_mix

CFG = load("config/company.json")


def test_balance_sheet_balances_every_scenario():
    for s in CFG["scenarios"]:
        assert build(CFG, s)["balance"].loc["Balance check (should be 0)"].abs().max() < 1e-9


def test_cash_flow_ties_to_balance_sheet_cash():
    r = build(CFG, "Base")
    d_cash = r["balance"].loc["cash"].diff().dropna()
    assert (d_cash - r["cashflow"].loc["Net change in cash"]).abs().max() < 1e-9


def test_minimum_cash_held_and_revolver_used_in_stress():
    x = copy.deepcopy(CFG)
    x["scenarios"]["Downside"]["revenue_growth"] = [-0.25, -0.1, 0, 0, 0]
    r = build(x, "Downside")
    assert r["balance"].loc["revolver"].max() > 0
    assert (r["balance"].loc["cash"].iloc[1:] >= x["minimum_cash"] - 1e-9).all() or r["balance"].loc["revolver"].max() >= x["revolver_limit"] - 1e-9


def test_retained_earnings_roll_forward():
    r = build(CFG, "Base")
    eq = r["balance"].loc["equity"]
    flows = r["income"].loc["Net income"] + r["cashflow"].loc["Dividends"] + r["cashflow"].loc["Share buybacks"]
    assert (eq.diff().dropna() - flows).abs().max() < 1e-9


def test_price_volume_mix_reconciles():
    v = price_volume_mix(load("config/budget_vs_actual.json"))["revenue_bridge"]
    assert abs(v["Budget revenue"] + v["Volume variance"] + v["Mix variance"] + v["Price variance"] - v["Actual revenue"]) < 1e-9
