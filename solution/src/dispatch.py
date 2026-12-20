"""Daily trading rule and grid-side settlement of hourly trades."""

import numpy as np
import pandas as pd

from .config import BUY_MW, CAPACITY_MWH, EFFICIENCY, HOURS, POWER_MW, SELL_MW


def baseline_daily_dispatch(prices):
    """Choose four buys followed by four sales. Neither set has to be consecutive."""
    n = len(prices)
    if n < 2 * HOURS:
        raise ValueError("A full cycle needs at least eight observed hours")

    # A cycle is compulsory, even if the best available trade loses money.
    best_revenue = -np.inf

    # The split is the first hour eligible for sale. Leave four hours on
    # each side. On a 24-hour day the first split is 4 and the last is 20.
    for split in range(HOURS, n - HOURS + 1):
        # Sort hour indices so we keep track of when to trade. Python's
        # stable sort keeps the earlier hour first when two prices tie.
        cheapest = sorted(range(split), key=lambda h: prices[h])
        dearest = sorted(range(split, n), key=lambda h: -prices[h])
        buys = cheapest[:HOURS]
        sales = dearest[:HOURS]

        cost = BUY_MW * prices[buys].sum()
        proceeds = SELL_MW * prices[sales].sum()
        revenue = proceeds - cost
        if revenue > best_revenue:
            best_revenue = revenue
            best_buys = buys
            best_sales = sales

    charge = np.zeros(n)
    discharge = np.zeros(n)
    charge[best_buys] = BUY_MW
    discharge[best_sales] = SELL_MW
    return charge, discharge


def baseline_dispatch(rows):
    """Build the hourly schedule in date order, including idle hours."""
    charge = np.zeros(len(rows))
    discharge = np.zeros(len(rows))
    # Group by date instead of slicing every 24 rows. March 11 has 23 hours.
    for _, day in rows.groupby(rows["Date"].dt.date):
        prices = day["Price"].to_numpy()
        daily_buys, daily_sales = baseline_daily_dispatch(prices)
        charge[day.index] = daily_buys
        discharge[day.index] = daily_sales
    return charge, discharge


def inventory_and_revenue(prices, charge, discharge):
    """Calculate end-of-hour inventory and net cash from grid-side flows."""
    # Each row represents one hour. Selling 8.5 MWh removes 10 MWh
    # internally. Apply the loss here only, since grid sales are already net.
    soc = np.cumsum(charge - discharge / EFFICIENCY)
    revenue = prices * (discharge - charge)
    revenue[revenue == 0] = 0.0  # Avoid printing negative zero for idle hours.
    return soc, revenue


def dispatch_frame(rows, site, charge, discharge, soc, revenue):
    """Use the same hourly output columns for both trading rules."""
    return pd.DataFrame({
        "timestamp": rows["Date"],
        "settlement_point": site,
        "price_usd_per_mwh": rows["Price"],
        "charge_mw": charge,
        "discharge_mw": discharge,
        "soc_mwh": soc,
        "revenue_usd": revenue,
    })


def settle(rows, site, charge, discharge):
    """Settle a baseline schedule and check the battery ends each day empty."""
    soc, revenue = inventory_and_revenue(rows["Price"].to_numpy(), charge, discharge)

    # Check the physical limits independently of the daily trading rule.
    if np.any((charge < 0) | (charge > POWER_MW) |
              (discharge < 0) | (discharge > POWER_MW)):
        raise ValueError("Power outside battery limits")

    if np.any((charge > 0) & (discharge > 0)):
        raise ValueError("Simultaneous charging and discharging")

    if np.any((soc < -1e-6) | (soc > CAPACITY_MWH + 1e-6)):
        raise ValueError("Inventory outside battery limits")

    last_hour = ~rows["Date"].dt.date.duplicated(keep="last")
    if not np.allclose(soc[last_hour], 0, atol=1e-6):
        raise ValueError("The battery must end every day empty")

    return dispatch_frame(rows, site, charge, discharge, soc, revenue)
