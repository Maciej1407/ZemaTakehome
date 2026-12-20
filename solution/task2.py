"""Task 2. Compare the same daily trading rule at every settlement point."""

from pathlib import Path

import numpy as np
import pandas as pd

if __package__:
    from .task1 import YEAR, CAPACITY_MWH, EFFICIENCY, baseline_dispatch, settle
else:
    from task1 import YEAR, CAPACITY_MWH, EFFICIENCY, baseline_dispatch, settle

FOLDER = Path(__file__).resolve().parent
RESULTS = FOLDER / "results"


def site_prices():
    """Read the year once and return each site's observations in time order."""
    data = FOLDER / "powerPrices"
    if not data.is_dir():
        data = FOLDER.parent / "powerPrices"
    prices = pd.read_csv(data / f"ERCOT_DA_Prices_{YEAR}.csv", parse_dates=["Date"])
    if prices.empty or prices["SettlementPoint"].isna().any():
        raise ValueError("Missing settlement points")
    if not prices["Date"].dt.year.eq(YEAR).all() or not np.isfinite(prices["Price"]).all():
        raise ValueError("Invalid date or price")
    if prices.duplicated(["SettlementPoint", "Date"]).any():
        raise ValueError("Repeated timestamp at a settlement point")

    # Compare like with like. Preserve the observed 23-hour day in March.
    timestamps = prices["Date"].sort_values().drop_duplicates().reset_index(drop=True)
    for site, group in prices.groupby("SettlementPoint"):
        rows = group[["Date", "Price"]].sort_values("Date").reset_index(drop=True)
        if not rows["Date"].equals(timestamps):
            raise ValueError(f"{site} has incomplete coverage for {YEAR}")
        yield site, rows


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
    records = []
    for site, rows in site_prices():
        charge, discharge = baseline_dispatch(rows)
        dispatch = settle(rows, site, charge, discharge)
        record = {"settlement_point": site, "year": YEAR, "hours": len(rows)}
        for name, value in metrics(dispatch).items():
            record["baseline_" + name] = value
        records.append(record)
    return pd.DataFrame(records).sort_values("baseline_revenue_usd", ascending=False)


def main():
    summary = baseline_summary()
    RESULTS.mkdir(exist_ok=True)
    # Keep a baseline copy so rerunning Task 2 preserves the Task 3 comparison.
    summary.to_csv(RESULTS / "BatterySummaryBaseline.csv", index=False, float_format="%.9f")
    output = RESULTS / "BatterySummary.csv"
    if not output.exists() or "improved_revenue_usd" not in pd.read_csv(output, nrows=0):
        summary.to_csv(output, index=False, float_format="%.9f")
    print(summary[["settlement_point", "baseline_revenue_usd"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
