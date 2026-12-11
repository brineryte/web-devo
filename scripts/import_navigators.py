import argparse
from pathlib import Path

from webdevo.config import DATA_DIR, PLANS_DIR
from webdevo.navigators import parse_navigators
from webdevo.planspec import save_spec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=DATA_DIR / "navigators-plan.txt")
    ap.add_argument("--encoding", default="utf-8")
    args = ap.parse_args()

    spec = parse_navigators(args.source.read_text(encoding=args.encoding))
    path = PLANS_DIR / "navigators.json"
    save_spec(spec, path)
    print(f"Wrote {path} ({len(spec.days)} days)")


if __name__ == "__main__":
    main()