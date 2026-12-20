# ERCOT battery dispatch | Implementation plan

**Start here.** Use 2018 for all three tasks and HB_WEST for the detailed dispatch. Build one physical model, two ways of choosing trades and one way of settling them. Get the baseline CSV working first. Keep this planning note outside the submission.

**Maciej** owns the assumptions, EDA, site decision, manual checks and final wording. **DeepSeek** implements and runs the pipeline. **Claude** independently verifies the brief, code and exported results. Start review as soon as the first dispatch exists.

## Three-hour schedule

| Elapsed | DeepSeek | Maciej and Claude | Exit check |
|---|---|---|---|
| 0–15 min | Load and audit 2018, define common output fields | Confirm the time grid and price tails | 14 comparable series |
| 15–45 | Implement daily rule, settlement and tests | Maciej checks 1 January. Claude reviews energy balance | Task 1 CSV and annual total |
| 45–60 | Loop over sites and compute metrics | Check ranking against buy and sell prices | Task 2 baseline summary |
| 60–105 | Solve one site, validate, then run all sites | Claude tests negative prices and boundaries | Two algorithms in the same summary |
| 105–130 | Produce three figures and supporting numbers | Maciej picks a site and a defensible price | Every claim traceable to a calculation |
| 130–155 | Finish README and draft results from actual outputs | Maciej edits the one-page write-up and AI note. Claude audits both CSVs | All five tasks covered |
| 155–180 | Reproduce in a clean directory, fix issues, freeze | Maciej checks repository, access and submission | Reserve the last 10 minutes for delivery |

If already underway, shorten development blocks. Protect the final 25 minutes. Drop optional extensions first.

## 1. Set up a small, reproducible project

Use Python with NumPy, pandas, SciPy and Matplotlib. Use the existing environment if suitable. Keep dependencies to the packages actually used. Write the versions tested in the README or requirements file.

- `run.py` loads prices, iterates over sites and writes outputs. Accept an input directory, year, site and output directory with defaults.
- `dispatch.py` contains the two strategies, one settlement function and one metrics function. Plain functions and arrays are enough.
- `plots.py` draws the three figures. `tests/test_dispatch.py` holds small deterministic cases.
- Put `BatteryDispatch.csv`, `BatterySummary.csv`, `figures/` and `WRITEUP.md` together in a fresh results directory. Keep code, tests, requirements and a short `README.md` at the repository root. Link the results from the README. Keep the written interpretation under version control so reruns cannot overwrite it.
- Support this command in the README — `python run.py --data powerPrices --year 2018 --site HB_WEST --out results`. Resolve the selected file by year. The README should explain where to put the supplied files and how to run tests.

### Audit before dispatch

1. Read `ERCOT_DA_Prices_2018.csv` with columns `Date,SettlementPoint,Price`. Parse the supplied clock labels, check the year, require finite numeric prices and reject duplicate (point, timestamp) keys. Sort chronologically within each point.
2. Check point counts, first and last timestamp, identical timestamp sets, dates covered, hours per date, missing values and negative/zero counts. Print a short audit. Compare timestamp sets directly, since matching counts can hide different gaps.
3. The 2018 file contains 122,626 rows across 14 points with 8,759 rows each. On 11 March the labels skip 02:00. On 4 November there is only one 01:00 per point. Check for 364 × 24 + 1 × 23 observations per point. Preserve the observed intervals as one hour each. Do not interpolate, add a repeated hour, infer a timezone conversion, or use a two-hour duration across the gap.
4. Keep spikes, zeroes and negative prices. There are 85 negative rows in 2018, 74 at HB_WEST. At 02:00 on 15 March, HB_WEST was −$0.13/MWh and HB_NORTH was $9.26/MWh. This is a useful example of local price separation. Establish its annual importance separately.
5. The same-year choice matters. HB_PAN first appears on 6 April 2019 with just 6,480 observations that year. Using 2018 gives all 14 points equal coverage. Include every point in the chosen year, including averages. Do not rank partial-year totals alongside annual totals.

## 2. Agree on the energy accounting once

Use the following explicit modelling convention. The 40 MWh is internal usable inventory. The 10 MW limits apply at the grid meter in each direction. Assign the entire 85% round-trip efficiency to discharge. This is a convenient convention because four hours buying 10 MW fill the battery. It leaves 34 MWh available for sale. A different placement of losses can change dispatch under binding power limits.

For each one-hour row let c be grid purchases in MW, d grid sales in MW, p the dollar price per MWh, and E the end-of-hour internal inventory in MWh.

    E[t] = E[t-1] + c[t] − d[t] / 0.85
    cash[t] = p[t] × (d[t] − c[t])
    0 ≤ c[t], d[t] ≤ 10      0 ≤ E[t] ≤ 40
    Charge and discharge cannot both be positive in an hour.

A sale of 8.5 MWh removes 10 MWh internally. A sale of 10 MWh removes 11.7647 MWh. The baseline uses equal 8.5 MW sales to span four hours. The improved method may sell up to the same 10 MW grid limit. Never multiply cash by efficiency again. Keep full precision in memory and export enough decimals to reconcile the totals.

Both strategies return grid charge and discharge arrays. Independently reconstruct inventory and cash in the shared settlement function. Check bounds and terminal conditions before using any totals. Fail on material violations rather than clipping inventory to hide an error.

## 3. Task 1 | Force one feasible daily cycle

**Why a split?** Ranking the whole day independently can sell at 08:00 using energy bought at 23:00. A single split keeps the rule easy to explain and guarantees one full charge followed by one full discharge. This is a specific interpretation of “~4 cheapest” and “~4 most expensive”. It deliberately excludes interleaved trades.

Start each day empty and let n be the number of observed hours.

1. Try every split k from 4 through n−4 inclusive. The prefix contains rows [0,k) and the suffix [k,n).
2. Pick the four cheapest prefix rows and four dearest suffix rows. They need not be consecutive. For equal prices use the earlier timestamp. For equal scores keep the earliest split.
3. Score each split as 8.5 × sum(sell prices) − 10 × sum(buy prices). Keep the best even when all are negative. Initialise the best score to negative infinity.
4. Set c = 10 on the four buys, d = 8.5 on the four sales, and all other entries to zero. Settle in time order. End empty through real sales. Never overwrite inventory at midnight. Flag any day shorter than eight rows.
5. Save all hours, including idle hours, for HB_WEST to `BatteryDispatch.csv`. Suggested columns are `timestamp,settlement_point,price_usd_per_mwh,charge_mw,discharge_mw,soc_mwh,revenue_usd`. Document end-of-hour SoC. Print and quote the annual sum in the write-up.

### Manual check for Maciej | HB_WEST, 1 January 2018

| Action | Hours as supplied | Prices ($/MWh) | Cash ($) |
|---|---|---|---:|
| Buy 10 MW each | 00, 01, 02, 03 | 27.51, 25.85, 26.07, 27.09 | −1,065.200 |
| Sell 8.5 MW each | 08, 09, 18, 19 | 59.67, 64.49, 66.64, 61.85 | +2,147.525 |

Recompute from the eight source rows. Net **$1,082.325** before rounding. Inventory after each action is 10, 20, 30, 40, 30, 20, 10, 0 MWh. It stays at 20 between the two sales blocks. Gross captured spread is $36.5325/MWh. This day also illustrates why a second charge between peaks might help.

## 4. Task 2 | Compare locations using common metrics

Run the exact Task 1 function on each point. Reuse its HB_WEST result for the detailed file. Keep one row per point in `BatterySummary.csv`, with `settlement_point`, `year`, `hours`, then two identical groups of columns prefixed `baseline_` and `improved_`. Add `uplift_usd` as improved minus baseline. Sort by improved annual revenue descending once available.

| Metric suffix | Calculation over the full year |
|---|---|
| revenue_usd | Sum of hourly net cash, including purchases |
| full_cycles | Equivalent full cycles = sum(d) / (0.85 × 40). Cross-check with sum(c) / 40 for empty endpoints. Retain fractions. |
| buy_usd_per_mwh | sum(p × c) / sum(c) |
| sell_usd_per_mwh | sum(p × d) / sum(d) |
| captured_spread_usd_per_mwh | Volume-weighted sale price minus volume-weighted purchase price |
| net_usd_per_mwh_sold | Annual net cash / sum(d), equal to sell price − buy price / 0.85 |

Define captured spread explicitly. The gross price difference and the realised margin after losses answer different questions. Leave ratios undefined when their denominator is zero. Baseline checks for every site are **365 cycles, 14,600 MWh purchased and 12,410 MWh sold**. The HB_WEST baseline summary must equal the detailed CSV sum within a cent.

For the site explanation, compare the leader and runner-up on purchase price, sale price and throughput. With empty endpoints, annual revenue = 34 × equivalent cycles × net margin per MWh sold. This separates how often profitable trades arise from how valuable each is. Use the data to test whether cheap charging, expensive sales or both explain the ranking. Prices alone cannot establish the physical cause of congestion.

## 5. Task 3 | Optimise the whole year with perfect foresight

**Recommended method.** Solve one chronological optimisation per site. The only required empty states are the start and end of the year. The optimiser may skip loss-making cycles, trade partial or multiple cycles, concentrate sales in better hours and carry inventory overnight. It sees every future price, so describe the result as a hindsight benchmark for energy arbitrage. The brief does not require forecasting.

1. For T prices, stack continuous variables in three blocks [c, d, E] of length T each. Start with E before hour 0 fixed at zero. Fix the final E to zero via its bounds. Use the same physical and cash equations as Task 1.
2. Minimise purchase cost minus sale proceeds. The coefficient blocks are [p, −p, zeros]. In each sparse equality row place −1 on c[t], +1/0.85 on d[t], +1 on E[t] and −1 on E[t−1] if t > 0. Right-hand side is zero. Use sparse diagonals or coordinate triples. A dense annual matrix wastes gigabytes.
3. For each hour with p ≤ 0 append one binary variable z with zero objective coefficient and bounds [0,1]. Add c ≤ 10z and d ≤ 10(1−z). Use SciPy's `milp` with sparse `LinearConstraint`, `Bounds` and integrality 1 only on these flags. Use the same formulation with all continuous variables when there are no flags.
4. Why these hours? If both flows are positive, reducing c by ε and d by 0.85ε leaves SoC unchanged and increases cash by 0.15pε. At positive prices simultaneous trades are therefore suboptimal. At zero they can inflate cycles for free. At negative prices the model can get paid to waste energy. The flags exclude that behaviour. In one isolated hour at −$100/MWh, buying 10 and selling 8.5 would falsely earn $150 with unchanged SoC.
5. Check solver success, objective bound or relative gap, and the returned schedule. Use a tight gap target, e.g. 1e−8, and report any failure. Compare recomputed revenue with minus the solver objective, and reconstructed SoC with the E block. Check flows and bounds to numerical tolerance, e.g. 1e−6. Investigate larger residuals.
6. Start with a synthetic day, then HB_WEST for the full year, then all points. The all-idle schedule and the entire baseline are feasible. Improved revenue must be at least max(0, baseline revenue) within solver tolerance. This holds annually. A single day can lose cash when the battery buys ahead of tomorrow.
7. Save both sets of metrics in the same 14-row summary. Keep improved hourly schedules available for charts and checks. A separate improved dispatch CSV is optional.

**Fallback only if the solver is blocking progress.** Use a five-state dynamic programme with inventory 0, 10, 20, 30, 40 MWh. From each state allow hold, buy 10 MW to move up one state, or sell 8.5 MW to move down one. Start with value 0 only at empty, all others at negative infinity. Keep the highest cumulative cash per reachable state each hour and store its predecessor. Backtrack from empty at year-end. This retains the baseline as a feasible schedule, prevents simultaneous actions and handles negative prices. Disclose the discrete action restriction and the 8.5 MW maximum sale under this approximation. Implement just one improved method.

## 6. Task 4 | Make three figures that answer different questions

Use readable text, consistent colours, units, descriptive titles and a legend wherever series could be confused. Save PNGs at slide size, e.g. 12 × 6 inches at 180 dpi. Inspect the exported images. Use actual results to write one takeaway per figure.

| File under figures/ | Construction | Question to answer |
|---|---|---|
| 01_typical_day.png | HB_WEST baseline by clock hour, 0–23. Align two panels with the mean price ($/MWh) above and mean charge and discharge power (MW) below. Show purchases below zero and sales above, labelled. Include idle rows in means. | When does the battery trade relative to the price shape? |
| 02_site_revenue.png | Horizontal paired bars for all points sorted by improved revenue. Shared axis in $ thousands/year, with a zero line and both methods labelled. | Does the preferred location change, and how large is the uplift? |
| 03_revenue_concentration.png | For the leading two locations, sum improved cash by calendar day and rank days independently from highest to lowest. Plot cumulative share of annual net revenue (%) against number of highest-earning days. Mark day 10. | How much of the apparent advantage depends on a few days? |

For figure 3, use positive annual totals. Negative days can make the curve exceed 100% before returning to 100%. Daily cash includes cross-midnight trades. Describe concentration of cash, not profit attributed to individual cycles. If this is hard to communicate, use monthly net revenue bars for the same two sites with month and $ thousands as axes.

## 7. Task 5 | Make a site decision and name a price

Write about one page. Draft the following in order and replace every placeholder from the final run.

1. **Decision.** “I would prioritise [location]. In 2018 it earned $[improved] versus $[baseline] under the daily rule and $[runner-up] at the next-best location under optimised dispatch.” State the absolute advantage and the top-ten-day concentration. An aggregate hub or zone is a price proxy. If an average leads, explain the choice of a more specific location. Physical connection economics are unobserved.
2. **Method and data.** Give the chosen year, HB_WEST baseline annual result, the inventory convention, the 40-in/34-out example and the observed short day. Explain the daily split, the optimisation, the effect of negative prices and the hindsight limitation.
3. **Value drivers.** Use actual weighted buy and sell prices, cycles and margin for the two contenders. Explain which difference mattered most. Include each chart's one-sentence finding, ideally with a number. Avoid unsupported causal claims.
4. **Willingness to pay.** Quote a dollar amount now and show the arithmetic. A transparent exercise assumption is ten equal end-of-year cash flows, 10% annual discount rate and zero residual value. The annuity factor is [1 − (1.10)^−10] / 0.10 = 6.14457. These are judgement calls, not supplied facts.
   - Let R be the chosen site's improved annual net trading revenue. With no additional costs, 6.14457 × R is the illustrative gross present value if 2018 repeats perfectly.
   - For a provisional bid ceiling choose and defend a capture fraction f and annual fixed cost F. One simple scenario is f = 75% to allow for imperfect foresight and an unrepresentative year, F = $0 because costs are unavailable. State that the 25% haircut is a judgement, not an estimate. Show 50%, 75% and 100% capture if space permits.
   - Maximum upfront project spend = max(0, 6.14457 × (f × R − F)). Deduct any separately assumed installation and connection costs before naming a battery-only price, floored at zero. If assuming zero, label the result an upper limit before those costs. Each $10,000/year of fixed costs reduces positive present value by about $61,446. Ignore degradation and cycle limits as instructed. No ancillary or capacity income.
   - If time allows, rerun only the chosen site on other available years and compare the annual results with 2018. Use the median annual revenue as a sensitivity to the repeat-year assumption. Keep the requested summary on a single common year.
5. **AI disclosure.** Record actual roles, an actual error or unhelpful suggestion if one occurred, how it was resolved, and the arithmetic and outputs Maciej personally checked. If there was no material error, say so and describe a genuine limitation. Never claim an AI calculation as a hand check or invent a mistake. Keep a short log during the work.

## 8. Independent review and delivery

| Test case | Expected result |
|---|---|
| Eight hours at $50/MWh | Baseline loses $300. Improved stays idle and earns $0. |
| Four hours at $20 then four at $80 | Both earn $1,920 from 40 MWh bought and 34 sold. |
| Four hours at $80 then four at $20 | Baseline loses $2,520. Improved earns $0 from an empty start. |
| One negative hour with empty endpoints | Improved makes no trades. No artificial $150 gain at −$100/MWh. |
| Two repetitions of four $20 then four $80 hours in one day | Baseline earns $1,920. Improved earns $3,840 and completes two equivalent cycles. |
| Four cheap hours at day-end followed by four expensive hours next morning | Improved can carry energy across midnight. Check the SoC trace. |
| Real 23-hour day, tied prices, missing or duplicate key | Preserve the short day, resolve ties deterministically, surface unexpected gaps or duplicate keys. |

Re-read both CSVs from disk. Check row counts, charge and discharge bounds, no simultaneous operation, inventory recurrence, first and last boundaries, daily baseline emptiness, revenue reconciliation and annual dominance. Run tests and the documented command in a clean output folder. Inspect all three PNGs and compare write-up numbers against the regenerated summary.

Use your own private repository for the confidential exercise. Include code, dependency instructions, tests, outputs, figures and write-up. Keep the supplied data and brief out of the repository unless their inclusion is authorised. Verify that generated outputs are tracked. Grant the named cQuant contact access and email the repository link yourself. If time runs out, submit working outputs and describe unfinished steps in comments or pseudocode, as the brief permits.

## Copy-ready handoffs

**DeepSeek**

> Read the original exercise and this plan. Implement sections 1–4 first in small, plain Python functions. Return the audit, first-day cash check, annual total and test results as soon as they run. Then implement the sparse optimisation in section 5, run all sites, produce the figures and supply the numbers for section 7. Keep the two strategies on the same accounting model. Report discrepancies and actual commands run. Do not invent findings, manual checks or an AI disclosure. Do not publish or send anything.

**Claude**

> Review independently against the original PDF. Start with the Task 1 CSV as soon as it exists. Recompute the first day and annual metrics from the raw rows and exported files without calling the implementation’s settlement helper. Challenge chronology, losses, negative prices, terminal SoC, capture-spread units and comparison fairness. Run the synthetic cases in section 8 and inspect the plots. Trace the site ranking and valuation back to the CSVs and stated assumptions. Report blocking issues first with a minimal reproducer, expected versus actual values and the smallest fix. Flag optional improvements separately. Leave the implementation untouched.
