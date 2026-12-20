"""Task 5. Check the two 2018 leaders against a timetable fixed in 2016."""

import pandas as pd

if __package__:
    from .src.config import RESULTS
    from .src.valuation import valuation_history
else:
    from src.config import RESULTS
    from src.valuation import valuation_history


def main():
    summary = pd.read_csv(RESULTS / "BatterySummary.csv")
    history = valuation_history(summary)
    history.to_csv(RESULTS / "Valuation.csv", index=False, float_format="%.6f")
    print(history.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
