"""Task 2. Compare the same daily trading rule at every settlement point."""

import pandas as pd

if __package__:
    from .src.config import RESULTS
    from .src.metrics import baseline_summary
else:
    from src.config import RESULTS
    from src.metrics import baseline_summary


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
