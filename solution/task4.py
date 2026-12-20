"""Task 4. Plot the typical day, annual site comparison and revenue concentration."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

RESULTS = Path(__file__).resolve().parent / "results"
INK = "#183049"
TEAL = "#00766F"
BLUE = "#3679AC"
ORANGE = "#CB6019"
GREY = "#A4B8CA"


def save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180)
    plt.close(fig)


def plot_typical_day(dispatch, out_path):
    # Average all observations at the same clock hour, including idle hours.
    # This answers what happens at 3am on average, even if some days we do nothing.
    hourly = dispatch.groupby(dispatch["timestamp"].dt.hour).mean(numeric_only=True)
    price = hourly["price_usd_per_mwh"]
    site = dispatch["settlement_point"].iloc[0]
    year = dispatch["timestamp"].dt.year.iloc[0]

    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(12, 6), layout="constrained")
    fig.suptitle(f"{site}   /   Average day under the baseline rule, {year}")
    top.plot(price.index, price, color=INK, marker="o", markersize=4, lw=2)
    top.fill_between(price.index, price, color=BLUE, alpha=0.08)
    top.set_ylabel("Mean price ($/MWh)")
    top.set_ylim(min(0, price.min()), price.max() * 1.24)
    top.set_title(f"Peak at {price.idxmax():02d}:00   ·   ${price.max():.2f}/MWh", loc="right", fontsize=11)

    # The CSV stores two positive flows. Flip purchases here so the bars
    # show which way the electricity is moving from the grid's perspective.
    bottom.bar(hourly.index, -hourly["charge_mw"], color=BLUE, label="Charge")
    bottom.bar(hourly.index, hourly["discharge_mw"], color=ORANGE, label="Discharge")
    bottom.axhline(0, color=INK, lw=1)
    bottom.set_ylabel("Mean grid power (MW)")
    bottom.set_xticks(hourly.index, [f"{h:02d}" for h in hourly.index])
    bottom.set_xlabel("Clock hour (HH)")
    bottom.legend(ncols=2, loc="upper left")
    bottom.set_xlim(-0.6, 23.6)
    save(fig, out_path)


def plot_site_revenue(summary, out_path):
    ranked = summary.sort_values("improved_revenue_usd", ascending=False)
    baseline = ranked["baseline_revenue_usd"] / 1000
    improved = ranked["improved_revenue_usd"] / 1000
    uplift = (improved - baseline) / baseline
    y = np.arange(len(ranked))

    fig, ax = plt.subplots(figsize=(12, 6), layout="constrained")
    fig.suptitle(f"Annual trading revenue across {len(ranked)} settlement points")
    ax.barh(y - 0.19, baseline, 0.36, color=GREY, label="Daily baseline")
    bars = ax.barh(y + 0.19, improved, 0.36, color=TEAL, label="Full-year optimisation")
    labels = [f"${amount:,.1f}k   {gain:+.1%}" for amount, gain in zip(improved, uplift)]
    ax.bar_label(bars, labels=labels, padding=5, fontsize=9, color=TEAL)
    ax.set_yticks(y, ranked["settlement_point"])
    ax.invert_yaxis()
    ax.set_xlim(0, improved.max() * 1.24)
    ax.grid(False, axis="y")
    ax.grid(True, axis="x")
    ax.set_xlabel(f"Net revenue in {ranked['year'].iloc[0]} ($ thousands)")
    fig.legend(loc="outside lower center", ncols=2)
    save(fig, out_path)


def plot_revenue_concentration(improved, summary, out_path):
    # Rank days within each location. A site's ten best days need not
    # coincide with the other site's ten best days.
    leaders = summary.nlargest(2, "improved_revenue_usd")["settlement_point"]
    days = improved.groupby(["settlement_point", improved["timestamp"].dt.date])["revenue_usd"].sum()

    fig, ax = plt.subplots(figsize=(12, 6), layout="constrained")
    fig.suptitle("How much annual revenue comes from the best trading days?")
    ax.set_title("Optimised dispatch   /   Each site ranked separately by daily net cash", fontsize=11)
    ax.axvline(10, color=GREY, linestyle="--")
    ax.axhline(1, color=GREY, linestyle=":")
    for site, colour in zip(leaders, [TEAL, "#7750A1"]):
        cash = days.loc[site].sort_values(ascending=False)
        # Negative days come last. The line can briefly exceed 100% because
        # a purchase today may finance a sale tomorrow.
        share = cash.cumsum() / cash.sum()
        count = np.arange(len(cash) + 1)
        label = f"{site}     {share.iloc[9]:.1%} in ten days"
        ax.plot(count, np.r_[0, share], label=label, color=colour, lw=2.5)
        ax.scatter(10, share.iloc[9], color=colour, edgecolor="white", zorder=3)
    ax.set_xticks([0, 10, 30, 60, 100, 150, 200, 250, 300, len(cash)])
    ax.set_xlim(0, len(cash))
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Number of highest-earning days")
    ax.set_ylabel("Share of annual net revenue (%)")
    ax.legend(loc="lower right")
    save(fig, out_path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    figures = args.out or args.results / "figures"

    plt.rcParams.update({
        "font.size": 11, "text.color": INK, "text.parse_math": False,
        "figure.titlesize": 17, "figure.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.edgecolor": GREY, "axes.labelcolor": INK,
        "axes.axisbelow": True, "axes.grid": True, "axes.grid.axis": "y",
        "grid.color": "#E2E9EF", "legend.frameon": False,
    })
    dispatch = pd.read_csv(args.results / "BatteryDispatch.csv", parse_dates=["timestamp"])
    summary = pd.read_csv(args.results / "BatterySummary.csv")
    improved = pd.read_csv(args.results / "BatteryDispatchImproved.csv", parse_dates=["timestamp"])

    plot_typical_day(dispatch, figures / "01_typical_day.png")
    plot_site_revenue(summary, figures / "02_site_revenue.png")
    plot_revenue_concentration(improved, summary, figures / "03_revenue_concentration.png")
    print(f"Wrote three figures to {figures}")


if __name__ == "__main__":
    main()
