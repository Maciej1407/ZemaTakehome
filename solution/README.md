# ERCOT battery dispatch

[Read the decision and valuation](results/WRITEUP.md) · [Follow the analysis](../initial_analysis.ipynb) · [Compare sites](results/BatterySummary.csv)

## Reproduce the results

Use the repository root as the working directory. Place the four supplied files named `ERCOT_DA_Prices_YYYY.csv` for 2016–2019 in `powerPrices/`. The confidential source files are excluded from this package. The scripts use the original Date, SettlementPoint and Price columns. Python 3.15.2 was used for the submitted run.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r solution/requirements.txt
python -m solution
```

Run one stage with `python -m solution.task5` or `python solution/task5.py`. Task 5 reads the site rankings made by Task 3.

All generated files go in `solution/results/`. The written assessment is maintained separately there and reruns leave it intact.

| Step | Calculation | Output |
|---|---|---|
| 1 | HB_WEST, 2018, one charge and discharge per day | BatteryDispatch.csv |
| 2 | Same daily rule across all 14 locations | BatterySummaryBaseline.csv and initial BatterySummary.csv |
| 3 | Full-year SciPy/HiGHS optimisation with checks against the baseline | BatterySummary.csv, BatteryDispatchImproved.csv, optimisation_report.csv |
| 4 | Slide-sized charts using saved schedules and site totals | figures/ |
| 5 | Fixed timetable from 2016 and annual perfect-foresight comparison for the two finalists | Valuation.csv |

The notebook is optional. Open it from the project root in VS Code or Jupyter with the same Python environment after running the scripts. The final cells calculate the present value and discount-rate sensitivity. The scripts can run without the notebook.

## Reading the numbers

Each supplied row represents one hour. Charge and discharge are positive grid MW. Inventory is end-of-hour internal MWh. Net revenue is sales less purchases, before site costs. A full cycle buys 40 MWh and sells 34 MWh. Equivalent cycles are purchased MWh divided by 40. Captured spread is the difference between volume-weighted sale and purchase prices. Net margin divides total net revenue by the energy sold.

Both strategies use historical prices. The daily rule sees the day ahead and the improved rule sees the entire year. The separate fixed timetable tests the effect of knowing only the clock hour at dispatch. The observed years are a short sample and zonal prices are a proxy for siting.

## Quick checks

HB_WEST on 1 January 2018 buys in hours 00–03 and sells in 08, 09, 18 and 19. Sales of $2,147.525 less $1,065.200 give $1,082.325. The notebook checks this example. The optimiser verifies power limits, the inventory path and the objective against reconstructed cash. To reproduce the small independent checks, run `python solution/checks.py`.
