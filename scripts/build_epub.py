import argparse
from pathlib import Path

from webdevo.build import build
from webdevo.planspec import load_spec

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", type=Path, help="e.g. plans/six-months.json")
    build(load_spec(ap.parse_args().plan))