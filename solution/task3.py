"""Task 3. Choose trades across the year and compare them with the daily rule."""

import pandas as pd

if __package__:
    from .src.config import RESULTS
    from .src.data import site_prices
    from .src.metrics import baseline_summary, compare_schedules
    from .src.optimisation import annual_dispatch
else:
    from src.config import RESULTS
    from src.data import site_prices
    from src.metrics import baseline_summary, compare_schedules
    from src.optimisation import annual_dispatch


def main():
    # Rebuild both schedules from the same prices and use the same metrics.
    baseline = baseline_summary()
    schedules, reports = [], []
    for site, rows in site_prices():
        dispatch, report = annual_dispatch(site, rows)
        schedules.append(dispatch)
        reports.append(report)

    summary = compare_schedules(baseline, schedules)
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
