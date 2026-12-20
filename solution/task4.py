"""Task 4. Plot the typical day, annual site comparison and revenue concentration."""

import argparse
from pathlib import Path

if __package__:
    from .src.config import RESULTS
    from .src.plots import create_figures
else:
    from src.config import RESULTS
    from src.plots import create_figures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    figures = args.out or args.results / "figures"

    create_figures(args.results, figures)
    print(f"Wrote three figures to {figures}")


if __name__ == "__main__":
    main()
