"""Evaluate a fixed 2016 timetable against annual perfect foresight."""

import numpy as np
import pandas as pd

from .config import DATA_DIR, YEAR
from .data import load_prices
from .dispatch import baseline_daily_dispatch
from .optimisation import annual_dispatch


def timetable(rows):
    # Apply the Task 1 split once to the average 2016 day at this location.
    hourly = rows.groupby(rows["Date"].dt.hour)["Price"].mean()
    buys, sales = baseline_daily_dispatch(hourly.to_numpy())
    return sales - buys


def fixed_revenue(rows, schedule):
    # Each row of the table is a day. On the spring clock change one hour
    # is missing, so sit out that whole day to avoid an incomplete cycle.
    prices = rows.assign(day=rows["Date"].dt.date, hour=rows["Date"].dt.hour)
    days = prices.pivot(index="day", columns="hour", values="Price")
    incomplete = days.isna().sum(axis=1)
    if incomplete.sum() != 1 or days[2].isna().sum() != 1 or len(days) != 365:
        raise ValueError("Unexpected coverage for a 2017–19 evaluation year")
    complete = days.loc[incomplete == 0]
    cash = complete.mul(schedule, axis="columns").sum(axis=1)
    return cash


def valuation_history(summary):
    """Evaluate the two 2018 leaders over the three evaluation years."""
    leaders = summary.nlargest(2, "improved_revenue_usd")
    records = []
    for site in leaders["settlement_point"]:
        schedule = timetable(load_prices(DATA_DIR, 2016, site))
        print(site, "Buy hours", np.flatnonzero(schedule < 0), "Sell hours", np.flatnonzero(schedule > 0))
        for year in (2017, 2018, 2019):
            rows = load_prices(DATA_DIR, year, site)
            cash = fixed_revenue(rows, schedule)
            if year == YEAR:
                optimum = leaders.set_index("settlement_point").loc[site, "improved_revenue_usd"]
            else:
                dispatch, _ = annual_dispatch(site, rows)
                optimum = dispatch["revenue_usd"].sum()
            records.append({
                "settlement_point": site,
                "year": year,
                "scheduled_days": len(cash),
                "fixed_usd": cash.sum(),
                "perfect_foresight_usd": optimum,
            })

    return pd.DataFrame(records)
