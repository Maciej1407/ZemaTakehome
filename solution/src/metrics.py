"""Performance measures and site rankings for the two dispatch rules."""

import numpy as np
import pandas as pd

from .config import CAPACITY_MWH, EFFICIENCY, YEAR
from .data import site_prices
from .dispatch import baseline_dispatch, settle


def metrics(dispatch):
    """Use actual traded volumes so partial cycles in Task 3 count correctly."""
    price = dispatch["price_usd_per_mwh"]
    charge = dispatch["charge_mw"]
    discharge = dispatch["discharge_mw"]
    bought = charge.sum()
    sold = discharge.sum()
    revenue = dispatch["revenue_usd"].sum()

    # Each row lasts one hour. A complete cycle buys 40 MWh and sells 34 MWh.
    if not np.isclose(sold, bought * EFFICIENCY, atol=1e-6, rtol=0):
        raise ValueError("Energy balance failed for an empty start and finish")
    buy_price = (price * charge).sum() / bought if bought else np.nan
    sell_price = (price * discharge).sum() / sold if sold else np.nan
    return {
        "revenue_usd": revenue,
        "full_cycles": bought / CAPACITY_MWH,
        "buy_usd_per_mwh": buy_price,
        "sell_usd_per_mwh": sell_price,
        "captured_spread_usd_per_mwh": sell_price - buy_price,
        "net_usd_per_mwh_sold": revenue / sold if sold else np.nan,
    }


def baseline_summary():
    """Rank the settlement points by annual baseline revenue."""
    records = []
    for site, rows in site_prices():
        charge, discharge = baseline_dispatch(rows)
        dispatch = settle(rows, site, charge, discharge)
        record = {"settlement_point": site, "year": YEAR, "hours": len(rows)}
        for name, value in metrics(dispatch).items():
            record["baseline_" + name] = value
        records.append(record)
    return pd.DataFrame(records).sort_values("baseline_revenue_usd", ascending=False)


def compare_schedules(baseline, schedules):
    """Add the optimised metrics and rank sites by improved revenue."""
    records = []
    for dispatch in schedules:
        site = dispatch["settlement_point"].iloc[0]
        record = {"settlement_point": site}
        for name, value in metrics(dispatch).items():
            record["improved_" + name] = value
        records.append(record)

    summary = baseline.merge(pd.DataFrame(records), on="settlement_point", validate="one_to_one")
    summary["uplift_usd"] = summary["improved_revenue_usd"] - summary["baseline_revenue_usd"]

    # The optimiser can always copy Task 1 or stay idle all year and earn zero.
    floor = summary["baseline_revenue_usd"].clip(lower=0)
    if (summary["improved_revenue_usd"] < floor - 0.01).any():
        raise ValueError("Optimised revenue fell below a feasible alternative")

    return summary.sort_values("improved_revenue_usd", ascending=False)
