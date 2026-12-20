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

Each numbered task also runs as a module or script, for example `python -m solution.task3` or `python solution/task3.py`. Tasks 1–3 read the price files directly. Task 3 rebuilds the baseline, so it can run on its own. Task 4 reads the dispatch and summary files from Tasks 1 and 3. Task 5 uses the rankings from Task 3 and the original prices.

All generated files go in `solution/results/`. The written assessment is maintained separately there and reruns leave it intact.

| Step | Calculation | Output |
|---|---|---|
| 1 | HB_WEST, 2018, one charge and discharge per day | BatteryDispatch.csv |
| 2 | Same daily rule across all 14 locations | BatterySummaryBaseline.csv and initial BatterySummary.csv |
| 3 | Full-year SciPy/HiGHS optimisation with checks against the baseline | BatterySummary.csv, BatteryDispatchImproved.csv, optimisation_report.csv |
| 4 | Slide-sized charts using saved schedules and site totals | figures/ |
| 5 | Fixed timetable from 2016 and annual perfect-foresight comparison for the two finalists | Valuation.csv |

The notebook is optional. Open it from the project root in VS Code or Jupyter with the same Python environment after running the scripts. The final cells calculate the present value and discount-rate sensitivity. The scripts can run without the notebook.

## Where to find the calculations

`__main__.py` runs the five numbered entry points in order. Each task calls the shared modules in [src/](src/) and writes its outputs. [src/README.md](src/README.md) describes each module.

| Module | Responsibility |
|---|---|
| [src/config.py](src/config.py) | Battery limits, efficiency, study year, settlement point and paths |
| [src/data.py](src/data.py) | Load and validate hourly prices for one site or all sites |
| [src/dispatch.py](src/dispatch.py) | Daily and annual baseline schedules, inventory and hourly cash |
| [src/optimisation.py](src/optimisation.py) | Sparse constraints, solver and checks against settled trades |
| [src/metrics.py](src/metrics.py) | Cycle counts, spreads, margins and site comparisons |
| [src/plots.py](src/plots.py) | Chart styling and the three figures |
| [src/valuation.py](src/valuation.py) | Fixed timetable and 2017–2019 revenue comparisons |

## Reading the numbers

Each supplied row represents one hour. Charge and discharge are positive grid MW. Inventory is end-of-hour internal MWh. Net revenue is sales less purchases, before site costs. A full cycle buys 40 MWh and sells 34 MWh. Equivalent cycles are purchased MWh divided by 40. Captured spread is the difference between volume-weighted sale and purchase prices. Net margin divides total net revenue by the energy sold.

Both strategies use historical prices. The daily rule sees the day ahead and the improved rule sees the entire year. The separate fixed timetable tests the effect of knowing only the clock hour at dispatch. The observed years are a short sample and zonal prices are a proxy for siting.

## Quick checks

Run `python -m solution.checks` or `python solution/checks.py` for five small dispatch checks. The optimiser also verifies power limits, the inventory path and the objective against reconstructed cash.

HB_WEST on 1 January 2018 buys in hours 00–03 and sells in 08, 09, 18 and 19. Sales of $2,147.525 less $1,065.200 give $1,082.325. The notebook checks this example.

## With more time

The code is currently organised by task: `task1.py`–`task5.py` each run one task and write its outputs, using the shared modules in [src/](src/). With more time I would split `src/` by responsibility:

| File | Would hold | Currently in |
|---|---|---|
| `battery.py` | Battery dynamics: power and capacity limits, round-trip efficiency, state of charge and grid-side cash, shared by every strategy | `config.py`, `dispatch.py` (`inventory_and_revenue`, `settle`), `optimisation.py` (`energy_balance`) |
| `optimisation.py` | The full-year optimisation algorithm only: constraints, solver call and reconciliation | `optimisation.py` |
| `metrics.py` | Metrics computed from a settled schedule, with no data loading or site loops | `metrics.py` (`baseline_summary` also runs the baseline for every site) |
