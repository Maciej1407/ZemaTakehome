"""Task 1. Run one daily battery cycle at HB_WEST in 2018.

Run python task1.py from the solution folder with NumPy and pandas installed.
The supplied powerPrices directory can be here or one level above.
"""

# Keep the battery constants and daily rule available to initial_analysis.ipynb.
if __package__:
    from .src.config import CAPACITY_MWH, DATA_DIR, EFFICIENCY, RESULTS, SITE, YEAR
    from .src.data import load_prices
    from .src.dispatch import baseline_daily_dispatch, baseline_dispatch, settle
else:
    from src.config import CAPACITY_MWH, DATA_DIR, EFFICIENCY, RESULTS, SITE, YEAR
    from src.data import load_prices
    from src.dispatch import baseline_daily_dispatch, baseline_dispatch, settle


def main():
    rows = load_prices(DATA_DIR, YEAR, SITE)
    charge, discharge = baseline_dispatch(rows)
    dispatch = settle(rows, SITE, charge, discharge)

    output = RESULTS / "BatteryDispatch.csv"
    output.parent.mkdir(exist_ok=True)
    dispatch.to_csv(output, index=False, date_format="%Y-%m-%d %H:%M:%S",
                    float_format="%.9f")
    annual_revenue = dispatch["revenue_usd"].sum()
    print(f"{SITE} {YEAR} annual net revenue: ${annual_revenue:,.2f}")


if __name__ == "__main__":
    main()
