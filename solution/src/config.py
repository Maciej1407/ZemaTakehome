"""Battery specifications, study selection and project paths."""

from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
RESULTS = FOLDER / "results"
DATA_DIR = FOLDER / "powerPrices"
if not DATA_DIR.is_dir():
    DATA_DIR = FOLDER.parent / "powerPrices"

YEAR = 2018
SITE = "HB_WEST"

CAPACITY_MWH = 40
POWER_MW = 10
EFFICIENCY = 0.85
HOURS = 4

# Four one-hour purchases fill the battery. Four equal sales deliver 34 MWh.
BUY_MW = CAPACITY_MWH / HOURS
SELL_MW = BUY_MW * EFFICIENCY
