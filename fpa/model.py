"""Driver-based, fully linked three-statement model (income statement, balance sheet, cash flow).

Linkages: net income -> retained earnings and CFO; working capital from DSO/DIO/DPO -> CFO;
capex and depreciation -> PP&E; debt amortization, dividends and buybacks -> CFF; cash flow -> balance sheet cash.
A revolver draws automatically to hold minimum cash and is repaid first when cash allows.
Interest is on opening balances, so the model has no circular reference. The balance sheet must balance every year.
"""
import json
from pathlib import Path

import pandas as pd


def load(path):
    return json.loads(Path(path).read_text())


def build(cfg: dict, scenario: str) -> dict:
    d = cfg["scenarios"][scenario]
    n = cfg["years"]
    ob = cfg["opening_balance_sheet"]
    years = [str(cfg["base_year"])] + [str(cfg["base_year"] + i) for i in range(1, n + 1)]
    IS, BS, CF = {}, {k: [v] for k, v in ob.items()}, {}
    rev_prev = cfg["base_income"]["revenue"]
    rows = {k: [] for k in ["Revenue", "COGS", "Gross profit", "SG&A", "R&D", "EBITDA", "Depreciation", "EBIT",
                            "Interest expense", "Interest income", "Pre-tax income", "Taxes", "Net income"]}
    cfr = {k: [] for k in ["Net income", "Depreciation", "(Increase) in receivables", "(Increase) in inventory",
                           "Increase in payables", "Increase in accrued liabilities", "Cash from operations", "Capex",
                           "Cash from investing", "Term debt repayment", "Revolver draw / (repayment)", "Dividends",
                           "Share buybacks", "Cash from financing", "Net change in cash"]}
    for i in range(n):
        b = {k: BS[k][-1] for k in BS}                      # opening balances
        rev = rev_prev * (1 + d["revenue_growth"][i])
        cogs = rev * (1 - d["gross_margin"][i])
        sga, rnd = rev * d["sga_pct"], rev * d["rnd_pct"]
        ebitda = rev - cogs - sga - rnd
        dep = b["ppe_net"] * cfg["depreciation_rate_of_opening_ppe"]
        ebit = ebitda - dep
        int_exp = b["term_debt"] * cfg["term_debt_rate"] + b["revolver"] * cfg["revolver_rate"]
        int_inc = b["cash"] * cfg["interest_on_cash"]
        ebt = ebit - int_exp + int_inc
        tax = max(ebt, 0) * cfg["tax_rate"]
        ni = ebt - tax

        ar, inv = rev * d["dso"] / 365, cogs * d["dio"] / 365
        ap, accr = cogs * d["dpo"] / 365, rev * d["accrued_pct"]
        capex = rev * d["capex_pct"]
        repay = min(cfg["term_debt_amortization"], b["term_debt"])
        div = max(ni, 0) * d["dividend_payout"]
        bb = d["buybacks"][i]
        cfo = ni + dep - (ar - b["accounts_receivable"]) - (inv - b["inventory"]) + (ap - b["accounts_payable"]) + (accr - b["accrued_liabilities"])
        pre_rev_cash = b["cash"] + cfo - capex - repay - div - bb
        # revolver: draw to restore minimum cash, repay when there's excess
        if pre_rev_cash < cfg["minimum_cash"]:
            rv = min(cfg["minimum_cash"] - pre_rev_cash, cfg["revolver_limit"] - b["revolver"])
        else:
            rv = -min(pre_rev_cash - cfg["minimum_cash"], b["revolver"])
        cash = pre_rev_cash + rv
        cff = -repay + rv - div - bb

        new = {"cash": cash, "accounts_receivable": ar, "inventory": inv, "ppe_net": b["ppe_net"] + capex - dep,
               "other_assets": b["other_assets"], "accounts_payable": ap, "accrued_liabilities": accr,
               "revolver": b["revolver"] + rv, "term_debt": b["term_debt"] - repay, "equity": b["equity"] + ni - div - bb}
        for k, v in new.items():
            BS[k].append(v)
        for k, v in zip(rows, [rev, cogs, rev - cogs, sga, rnd, ebitda, dep, ebit, int_exp, int_inc, ebt, tax, ni]):
            rows[k].append(v)
        for k, v in zip(cfr, [ni, dep, -(ar - b["accounts_receivable"]), -(inv - b["inventory"]), ap - b["accounts_payable"],
                              accr - b["accrued_liabilities"], cfo, -capex, -capex, -repay, rv, -div, -bb, cff, cfo - capex + cff]):
            cfr[k].append(v)
        rev_prev = rev

    inc = pd.DataFrame(rows, index=years[1:]).T
    cf = pd.DataFrame(cfr, index=years[1:]).T
    bs = pd.DataFrame(BS, index=years).T
    bs.loc["Total assets"] = bs.loc[["cash", "accounts_receivable", "inventory", "ppe_net", "other_assets"]].sum()
    bs.loc["Total liabilities"] = bs.loc[["accounts_payable", "accrued_liabilities", "revolver", "term_debt"]].sum()
    bs.loc["Total liabilities & equity"] = bs.loc["Total liabilities"] + bs.loc["equity"]
    bs.loc["Balance check (should be 0)"] = bs.loc["Total assets"] - bs.loc["Total liabilities & equity"]
    debt = bs.loc["revolver"] + bs.loc["term_debt"]
    ratios = pd.DataFrame({
        "Revenue growth": inc.loc["Revenue"].pct_change().fillna(inc.loc["Revenue"].iloc[0] / cfg["base_income"]["revenue"] - 1),
        "Gross margin": inc.loc["Gross profit"] / inc.loc["Revenue"],
        "EBITDA margin": inc.loc["EBITDA"] / inc.loc["Revenue"],
        "Free cash flow": cf.loc["Cash from operations"] + cf.loc["Capex"],
        "FCF conversion (FCF / NI)": (cf.loc["Cash from operations"] + cf.loc["Capex"]) / inc.loc["Net income"],
        "Net debt / EBITDA": (debt[1:] - bs.loc["cash"][1:]) / inc.loc["EBITDA"],
        "Interest coverage (EBIT / interest)": inc.loc["EBIT"] / inc.loc["Interest expense"],
        "ROE": inc.loc["Net income"] / bs.loc["equity"][:-1].values,
        "Cash conversion cycle (days)": pd.Series(d["dso"] + d["dio"] - d["dpo"], index=years[1:]),
        "Revolver drawn": bs.loc["revolver"][1:],
    }).T
    return {"income": inc, "balance": bs, "cashflow": cf, "ratios": ratios}
