# ERCOT battery dispatch | 2018

**I’d prioritise LZ_WEST for flexible dispatch and cap the upfront spend at $3.15 million before site and operating costs.** It led both 2018 strategies. With perfect foresight it earned $840,779, ahead of LZ_RAYBN by $25,171. I’d test forecast quality before committing because fixing the trading hours changes the ranking.

## What drove the result?

In 2018 all 14 points share 8,759 timestamps. HB_PAN appears partway through 2019. I treated each row as one hour, preserving the short day on 11 March and all 85 negative prices.

**HB_WEST earned $676,010** under the daily rule. To avoid selling before buying, I tried every split of each day and kept the best four purchases before the split and four sales afterwards. I applied the loss on discharge.I applied the whole 85% once, on the way out, so four hours of buying at 10 MW fill the 40 MWh capacity exactly and each MWh bought is paid at its market price. The loss then shows up only as less energy sold: 34 MWh for every 40 MWh bought.

Four 10 MWh purchases fill the battery and leave 34 MWh to sell in four equal lots. All sites completed 365 cycles. LZ_WEST spent $7,631 more than LZ_RAYBN on purchases but received $19,359 more from sales, a net advantage of $11,728.The differences come mainly from sale prices. Every site completed the same 365 cycles, so revenue depends only on the prices captured. Average sale prices ranged from $73.38/MWh at HB_WEST to $83.62/MWh at LZ_WEST, a $10.24 gap, against only $3.71 for purchase prices. HB_WEST bought cheapest, at $16.07/MWh, yet ranked tenth because its peaks were the lowest. Load zones took the top six places, while the averaged hubs, HB_BUSAVG and HB_HUBAVG, ranked near the bottom because averaging across locations smooths out local price spikes.

I then optimised the full year, starting and ending empty. The battery can skip trades, recharge or carry energy overnight. At non-positive prices a binary switch prevents simultaneous buying and selling, which could otherwise earn money through energy losses.

At LZ_WEST the margin per MWh sold fell from $60.35 to $50.56 but equivalent cycles rose from 365 to 489. A second cycle helped earn another $600 on 10 December. On 22 July, shifting 4.5 MWh into the three highest-priced hours earned another $5,387 without increasing volume.

## What the figures show

- [Typical day](figures/01_typical_day.png) — HB_WEST charged most at 03:00 and sold most at 16:00, when the mean price peaked at $82.50/MWh.
- [Site comparison](figures/02_site_revenue.png) — Every site gained 10.2–12.3%, with LZ_WEST rising from $748,896 to $840,779.
- [Concentration](figures/03_revenue_concentration.png) — Ten days generated 42.7% of LZ_WEST’s optimised revenue and 45.9% of LZ_RAYBN’s. Nine of each site’s top ten fell in July.

## What I’d pay

I used each finalist’s average 2016 day to fix trading hours in advance. Both bought at 01:00–04:00 and sold at 14:00–17:00 inclusive, skipping the short spring day. In 2017–19, [LZ_WEST earned $190k, $513k and $1.10m](Valuation.csv). LZ_RAYBN won the fixed comparison in 2018 and 2019. LZ_WEST won all three years with foresight. I selected the pair using 2018, so this tests timing within that pair.

I use the median fixed-schedule year to limit the influence of 2019. I assume ten year-end payments, a 10% required return and zero resale value. **$512,835 × 6.14457 ≈ $3.15m**. Repeating the weakest year gives only $1.17m. I’d deduct installation and connection costs plus $61,446 per $10,000 of annual fixed costs. I exclude degradation and other revenue streams.

## AI use and checks

I put together the facts and worked through the reasoning step by step in my notebook. I reviewed the code that produced the figures and ran it myself to check the outputs. Given the time constraint, I asked AI to turn my findings and reasoning into prose for this write-up.

I also used ChatGPT and DeepSeek to help formulate the optimisation, write and refactor Python, and check results. ChatGPT initially gave me two example dates without showing how it selected them. I asked for the selection to be reproducible, so the notebook now ranks days by the additional revenue earned and checks that both schedules started and finished empty.

Given the time constraint, much of the implementation was written by AI under my supervision. I dictated the logic I wanted in bullet points, including the edge cases: the 23-hour day on 11 March, the negative prices, buying before selling within each day, starting and ending the year empty, and HB_PAN only covering part of 2019. The AI got some of this wrong at first. Its optimisation could buy and sell in the same hour at negative prices, earning money just by wasting energy, so I worked through that by hand and added the switch that rules it out. I then used AI to check the work, and checked the key numbers myself: the HB_WEST example for 1 January ($1,082.325), the five known-answer checks in `checks.py`, and the optimiser's cash against its replayed trades. I also used AI for the plots, which were time-consuming to build but quick for me to verify. It tends to write a lot of defensive code, which I kept because I wanted the pipeline to be robust.

## What I would have done with more time

One of the findings I found particularly interesting was just how dependent the annual trading revenue was on a relatively small number of exceptionally profitable days. This raises an important question when considering the actual value of the battery. How much of this revenue can we reasonably expect to repeat?

Given more time, I would have explored the following:

- **Historical robustness.** Extend the analysis across a longer historical period to establish how frequently extreme pricing events occur and how consistent the relative performance of the different settlement points is.
- **Battery valuation.** Develop a discounted cash flow model using the annual trading revenues, making explicit assumptions about the battery's useful life, discount rate, operating costs and degradation. This would give an indication of how much I would be willing to pay for the battery today.
- **Conservative stress testing.** Recalculate revenues under scenarios where extreme prices are capped or the frequency of exceptional pricing events is reduced. I would be interested in seeing how much of the investment case remains viable under more ordinary market conditions.
- **Code organisation.** I split the analysis into `task1.py`–`task5.py` so it's easy to review against the brief, but otherwise I wouldn't have organised it by task. The logic is already modularised in `src/` (dispatch, energy balance, metrics and so on) and `python -m solution` runs everything from one entry point, for reuse. Still, I'd have liked a more intuitive design, built around the model, with separate files for the battery dynamics, the optimisation and the metrics (see the README). I'd also have renamed `initial_analysis.ipynb`. Despite its name it holds the full analysis, but I ran into issues with Git and the label stuck.
- **Imperfect foresight.** Investigate how much of the theoretical optimum could realistically be captured using price forecasts available at the time of making trading decisions.

Ultimately, whilst I would expect extreme pricing events to remain a feature of electricity markets, I would be reluctant to base an investment decision on the assumption that their historical frequency, magnitude and predictability will persist. I would therefore want to establish a range of plausible valuations before committing to a particular investment figure.