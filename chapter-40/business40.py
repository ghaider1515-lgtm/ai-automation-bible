"""A one-period service model and a separate first-year buyer estimate in USD."""
from decimal import getcontext
from decimal import Decimal as D, ROUND_CEILING, ROUND_HALF_UP
import json
from pathlib import Path
import sys

INPUT = json.loads(Path(__file__).with_name("assumptions.json").read_text())


def show(n):
    return str(n.quantize(D(".01"), rounding=ROUND_HALF_UP)) if n is not None else None


# book-start capacity
def break_even(fixed, price, variable):
    contribution = price - variable
    if contribution <= 0:
        return None
    needed = fixed / contribution
    return int(needed.to_integral_value(rounding=ROUND_CEILING))
# book-end capacity


def model(values):
    if set(values) != set(INPUT):
        raise ValueError("check inputs")
    for key, value in values.items():
        if type(value) is not type(INPUT[key]):
            raise ValueError(key)
    x = {k:D(v) for k,v in values.items()}
    if any(not v.is_finite() or v < 0 or v > 10**9 or v.as_tuple().exponent < -6
           for v in x.values()) or x["reusable"] > 1:
        raise ValueError("check ranges")
    fee = x["monthly_fee"]
    n = x["accounts"]
    revenue = fee*n
    inference = x["attempts"]*x["per_attempt"]
    variable = inference+x["hosting_per_shop"]+x["support_hours"]*x["support_rate"]
    fixed = x["overhead"] + x["marketing"]
    gross = revenue-n*variable
    acquired = x["customers_won"]
    hours = x["cases"]*x["minutes_saved"]/60
    benefit = 12*hours*x["hour_value"]*x["reusable"]
    cost = x["buyer_setup"]+12*fee
    return {"monthly_revenue":show(revenue), "monthly_inference":show(inference*n),
            "direct_per_account":show(variable),"gross_profit":show(gross),
            "gross_margin_pct":show(100*gross/revenue if revenue else None),
            "after_fixed":show(gross-fixed),"break_even":break_even(fixed,fee,variable),
            "acquisition":show(x["marketing"]/acquired if acquired else None),
            "buyer_annual_cost":show(cost),"buyer_annual_value":show(benefit),
            "buyer_roi_pct":show(100*(benefit-cost)/cost if cost else None)}


if __name__ == "__main__":
    getcontext().prec = 60
    values = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else INPUT
    print(json.dumps(model(values),indent=2))
