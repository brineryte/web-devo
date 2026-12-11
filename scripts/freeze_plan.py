import argparse
import sys

from webdevo.config import DATA_DIR, DAYS, PLANS_DIR, TITLE
from webdevo.parser import load_all
from webdevo.plan import build_plan, freeze
from webdevo.planspec import save_spec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite an existing plan")
    args = ap.parse_args()

    path = PLANS_DIR / "six-months.json"
    if path.exists() and not args.force:
        sys.exit(f"{path} exists. Use --force to re-optimize and overwrite.")

    chapters = [c for b in load_all(DATA_DIR) for c in b.chapters]
    save_spec(freeze(build_plan(chapters, DAYS), TITLE), path)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()