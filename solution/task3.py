"""Task 3. Choose trades across the year and compare them with the daily rule."""

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix, diags, eye, hstack, vstack

if __package__:
    from .task1 import POWER_MW, CAPACITY_MWH, EFFICIENCY
    from .task2 import RESULTS, baseline_summary, metrics, site_prices
else:
    from task1 import POWER_MW, CAPACITY_MWH, EFFICIENCY
    from task2 import RESULTS, baseline_summary, metrics, site_prices


def energy_balance(hours, switches):
    """Tie each hour's closing inventory to the trades and previous inventory."""
    # SciPy reads one long list of buys, sales, closing inventories and switches.
    # Each row says -buy + sale / 0.85 + closing stock - opening stock = 0.
    # Selling 8.5 MWh therefore takes 10 MWh out of the battery.
    current = eye(hours, format="csr")
    previous = diags([1.0], [-1], shape=(hours, hours))
    change = current - previous

    # The first row has no previous hour. That gives us an empty start.
    # Each row uses at most four numbers, so store only the non-zero entries.
    unused = csr_matrix((hours, switches))
    balance = hstack([-current, current / EFFICIENCY, change, unused])
    return LinearConstraint(balance, 0, 0)


def trading_direction(hours, flagged):
    """Rule out buying and selling in the same zero or negative price hour."""
    # At -$100/MWh buying 10 and selling 8.5 would earn $150 with no change
    # in inventory. At zero this would inflate the cycle count for free.
    # At positive prices removing the same pair of trades always earns more.
    count = len(flagged)
    selected = eye(hours, format="csr")[flagged]
    unused = csr_matrix((count, hours))
    limit = POWER_MW * eye(count)

    # Each switch z is 0 or 1. Both settings allow the battery to sit idle.
    # buy <= 10*z and sale <= 10*(1-z), written with z on the left.
    buys = hstack([selected, unused, unused, -limit])
    sales = hstack([unused, selected, unused, limit])
    upper = np.r_[np.zeros(count), np.full(count, POWER_MW)]
    return LinearConstraint(vstack([buys, sales]), -np.inf, upper)


def improved_dispatch(prices, mip_rel_gap=1e-8):
    """Optimise with the full price history visible. This is a hindsight benchmark."""
    prices = np.asarray(prices, dtype=float)
    if prices.ndim != 1 or not prices.size or not np.isfinite(prices).all():
        raise ValueError("Expected a non-empty series of finite hourly prices")

    hours = len(prices)
    flagged = np.flatnonzero(prices <= 0)
    switches = len(flagged)

    # SciPy minimises the purchase bill less the sale proceeds. Holding
    # energy and setting a switch have no direct cash value.
    objective = np.r_[prices, -prices, np.zeros(hours + switches)]
    upper = np.r_[
        np.full(hours, POWER_MW),       # grid purchases
        np.full(hours, POWER_MW),       # grid sales
        np.full(hours, CAPACITY_MWH),   # stored energy
        np.ones(switches),
    ]
    # Only the final hour of the year has to finish empty. This lets us
    # buy this evening and sell tomorrow morning.
    upper[3 * hours - 1] = 0
    constraints = [energy_balance(hours, switches)]
    integrality = None
    if switches:
        constraints.append(trading_direction(hours, flagged))
        # Make just the switches integers. Partial trades are allowed.
        integrality = np.zeros(len(objective), dtype=int)
        integrality[3 * hours:] = 1

    result = milp(
        objective, bounds=Bounds(0, upper), constraints=constraints,
        integrality=integrality, options={"mip_rel_gap": mip_rel_gap},
    )
    if not result.success:
        raise RuntimeError(result.message)
    if switches and not 0 <= result.mip_gap <= mip_rel_gap * 1.01:
        raise RuntimeError(f"Unexpected optimisation gap of {result.mip_gap}")

    # Take the three hourly arrays back out in the same order as above.
    charge, discharge, inventory = result.x[:3 * hours].reshape(3, hours)
    return charge, discharge, inventory, result


def annual_dispatch(site, rows):
    """Replay the trades to check the solver's inventory and cash calculations."""
    prices = rows["Price"].to_numpy()
    charge, discharge, model_soc, result = improved_dispatch(prices)
    soc = np.cumsum(charge - discharge / EFFICIENCY)
    cash = prices * (discharge - charge)
    for values in (charge, discharge, cash):
        values[values == 0] = 0.0  # Avoid printing negative zero in the CSV.

    tolerance = 1e-6
    for flow in (charge, discharge):
        if not np.isfinite(flow).all() or flow.min() < -tolerance or flow.max() > POWER_MW + tolerance:
            raise ValueError(f"{site} has invalid grid power")
    if np.any((charge > tolerance) & (discharge > tolerance)):
        raise ValueError(f"{site} buys and sells simultaneously")
    if soc.min() < -tolerance or soc.max() > CAPACITY_MWH + tolerance or abs(soc[-1]) > tolerance:
        raise ValueError(f"{site} has invalid inventory")

    # If we earned $500, the minimised objective should be -$500.
    soc_error = np.max(np.abs(soc - model_soc))
    cash_error = cash.sum() + result.fun
    if soc_error > tolerance or abs(cash_error) > 0.0001:
        raise ValueError(f"{site} settlement disagrees with the solver")

    dispatch = pd.DataFrame({
        "timestamp": rows["Date"],
        "settlement_point": site,
        "price_usd_per_mwh": prices,
        "charge_mw": charge,
        "discharge_mw": discharge,
        "soc_mwh": soc,
        "revenue_usd": cash,
    })
    flags = int((prices <= 0).sum())
    report = {
        "settlement_point": site,
        "solver": "MILP" if flags else "LP",
        "flagged_hours": flags,
        "solver_status": result.status,
        "solver_message": result.message,
        "mip_gap": result.mip_gap if flags else None,
        "mip_dual_bound_usd": result.mip_dual_bound if flags else None,
        "mip_node_count": result.mip_node_count if flags else None,
        "solver_objective_usd": result.fun,
        "revenue_residual_usd": cash_error,
        "soc_residual_mwh": soc_error,
    }
    return dispatch, report


def main():
    # Rebuild both schedules from the same prices and use the same metrics.
    baseline = baseline_summary()
    schedules, reports, records = [], [], []
    for site, rows in site_prices():
        dispatch, report = annual_dispatch(site, rows)
        schedules.append(dispatch)
        reports.append(report)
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

    summary = summary.sort_values("improved_revenue_usd", ascending=False)
    RESULTS.mkdir(exist_ok=True)
    summary.to_csv(RESULTS / "BatterySummary.csv", index=False, float_format="%.9f")
    pd.concat(schedules).to_csv(
        RESULTS / "BatteryDispatchImproved.csv", index=False, float_format="%.9f",
        date_format="%Y-%m-%d %H:%M:%S",
    )
    pd.DataFrame(reports).to_csv(RESULTS / "optimisation_report.csv", index=False, float_format="%.9f")
    print(summary[["settlement_point", "improved_revenue_usd", "uplift_usd"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
