"""Load the supplied hourly prices and validate their coverage."""

import numpy as np
import pandas as pd

from .config import DATA_DIR, YEAR


def load_prices(data_dir, year, site):
    path = data_dir / f"ERCOT_DA_Prices_{year}.csv"
    data = pd.read_csv(path, parse_dates=["Date"])
    rows = data.loc[data["SettlementPoint"] == site, ["Date", "Price"]].copy()
    if rows.empty:
        raise ValueError(f"No prices for {site} in {year}")
    if rows["Date"].duplicated().any() or not rows["Date"].dt.year.eq(year).all():
        raise ValueError("Check for duplicate timestamps or dates outside the year")
    if not np.isfinite(rows["Price"]).all():
        raise ValueError("Missing or invalid price")
    return rows.sort_values("Date").reset_index(drop=True)


def site_prices():
    """Read the year once and return each site's observations in time order."""
    prices = pd.read_csv(DATA_DIR / f"ERCOT_DA_Prices_{YEAR}.csv", parse_dates=["Date"])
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
