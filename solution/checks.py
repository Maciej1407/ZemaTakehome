"""Small examples with known answers for the two dispatch rules."""

import numpy as np
if __package__:
    from .task1 import baseline_daily_dispatch
    from .task3 import improved_dispatch
else:
    from task1 import baseline_daily_dispatch
    from task3 import improved_dispatch


def check(prices, expected_daily, expected_optimised):
    prices = np.asarray(prices, dtype=float)
    charge, discharge = baseline_daily_dispatch(prices)
    daily_cash = prices @ (discharge - charge)
    np.testing.assert_allclose(daily_cash, expected_daily, atol=1e-6)

    charge, discharge, inventory, _ = improved_dispatch(prices)
    np.testing.assert_allclose(prices @ (discharge - charge), expected_optimised, atol=1e-6)
    np.testing.assert_allclose(inventory[-1], 0, atol=1e-6)


if __name__ == "__main__":
    # Four cheap buys cost 800. Selling 34 MWh at 80 earns 2,720.
    cycle = [20] * 4 + [80] * 4
    check(cycle, 1920, 1920)
    check(cycle * 2, 1920, 3840)
    check([50] * 8, -300, 0)
    check(cycle[::-1], -2520, 0)

    # With one negative hour and empty endpoints the only valid trade is idle.
    charge, discharge, _, _ = improved_dispatch([-100])
    np.testing.assert_allclose([charge, discharge], 0, atol=1e-6)
    print("All five dispatch checks passed.")
