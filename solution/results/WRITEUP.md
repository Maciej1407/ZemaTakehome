# ERCOT battery dispatch | 2018

**I’d prioritise LZ_WEST for flexible dispatch and cap the upfront spend at $3.15 million before site and operating costs.** It led both 2018 strategies. With perfect foresight it earned $840,779, ahead of LZ_RAYBN by $25,171. I’d test forecast quality before committing because fixing the trading hours changes the ranking.

## What drove the result?

In 2018 all 14 points share 8,759 timestamps. HB_PAN appears partway through 2019. I treated each row as one hour, preserving the short day on 11 March and all 85 negative prices.

**HB_WEST earned $676,010** under the daily rule. To avoid selling before buying, I tried every split of each day and kept the best four purchases before the split and four sales afterwards. I applied the loss on discharge. Four 10 MWh purchases fill the battery and leave 34 MWh to sell in four equal lots. All sites completed 365 cycles. LZ_WEST spent $7,631 more than LZ_RAYBN on purchases but received $19,359 more from sales, a net advantage of $11,728.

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
