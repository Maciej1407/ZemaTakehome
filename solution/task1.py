"""Task 1. Run one daily battery cycle at HB_WEST in 2018.

Run python task1.py from the solution folder with NumPy and pandas installed.
The supplied powerPrices directory can be here or one level above.
"""

from pathlib import Path

import numpy as np
import pandas as pd

YEAR = 2018
SITE = "HB_WEST"
CAPACITY_MWH = 40
POWER_MW = 10
EFFICIENCY = 0.85
HOURS = 4

# Four one-hour purchases fill the battery. Four equal sales deliver 34 MWh.
BUY_MW = CAPACITY_MWH / HOURS

SELL_MW = BUY_MW * EFFICIENCY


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


def baseline_daily_dispatch(prices):
    """Choose four buys followed by four sales. Neither set has to be consecutive."""
    n = len(prices)
    if n < 2 * HOURS:
        raise ValueError("A full cycle needs at least eight observed hours")

    # A cycle is compulsory, even if the best available trade loses money. This is mentioned in task 3, 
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


def settle(rows, site, charge, discharge):
    """Calculate end-of-hour inventory and net cash from grid-side flows."""
    # Each row represents one hour. Selling 8.5 MWh removes 10 MWh
    # internally. Apply the loss here only, since grid sales are already net.
    soc = np.cumsum(charge - discharge / EFFICIENCY)
    revenue = rows["Price"].to_numpy() * (discharge - charge)
    revenue[revenue == 0] = 0.0  # Avoid printing negative zero for idle hours.


    # AI-generated validation checks to independently verify that
    # the dispatch respects the battery's physical constraints,
    # including power limits, capacity and daily terminal inventory.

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

    return pd.DataFrame({
        "timestamp": rows["Date"],
        "settlement_point": site,
        "price_usd_per_mwh": rows["Price"],
        "charge_mw": charge,
        "discharge_mw": discharge,
        "soc_mwh": soc,
        "revenue_usd": revenue,
    })


def main():
    folder = Path(__file__).resolve().parent
    data_dir = folder / "powerPrices"
    if not data_dir.is_dir():
        data_dir = folder.parent / "powerPrices"

    rows = load_prices(data_dir, YEAR, SITE)
    charge, discharge = baseline_dispatch(rows)
    dispatch = settle(rows, SITE, charge, discharge)

    output = folder / "results" / "BatteryDispatch.csv"
    output.parent.mkdir(exist_ok=True)
    dispatch.to_csv(output, index=False, date_format="%Y-%m-%d %H:%M:%S",
                    float_format="%.9f")
    annual_revenue = dispatch["revenue_usd"].sum()
    print(f"{SITE} {YEAR} annual net revenue: ${annual_revenue:,.2f}")


if __name__ == "__main__":
    main()
