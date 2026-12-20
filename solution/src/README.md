# src: shared calculations

The task files in [solution/](../) import these modules. Each module does one job, and the tasks only load data, call them and write results. The modules use relative imports, so run them through the tasks or `python -m solution` rather than directly.

| Module | What it does | Used by |
|---|---|---|
| [config.py](config.py) | Battery specification (10 MW, 40 MWh, 85% round trip), study year and site, and the data and results paths | All |
| [data.py](data.py) | Loads the hourly price files and validates them: no duplicate timestamps, dates in the right year, no missing prices | Tasks 1–3, 5 |
| [dispatch.py](dispatch.py) | The daily rule (four buys before four sales each day), end-of-hour inventory, hourly cash and the output columns shared by both strategies | Tasks 1–3, 5 |
| [optimisation.py](optimisation.py) | Full-year optimisation with SciPy/HiGHS: energy balance, power and capacity limits, the switch that stops buying and selling in the same hour at zero or negative prices, and a replay of the trades to check the solver | Tasks 3, 5 |
| [metrics.py](metrics.py) | Annual revenue, full cycles, captured spread and margin per site, and the comparison of the two strategies | Tasks 2–3 |
| [plots.py](plots.py) | The three figures: typical day, revenue by site, and revenue concentration | Task 4 |
| [valuation.py](valuation.py) | A fixed trading timetable taken from 2016 and tested on 2017–2019 against perfect foresight | Task 5 |
| [checks.py](checks.py) | Five small price series with known answers for both dispatch rules. Run `python -m solution.checks` | — |
