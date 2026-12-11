from pathlib import Path

TITLE = "Read the Bible in 6 Months"
DAYS = 180
DATA_DIR = Path(__file__).resolve().parents[2] / "data"

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "out"            # add "out/" to .gitignore
AUTHOR = "World English Bible"       # placeholder; see the publishing note below
PLANS_DIR = ROOT / "plans"