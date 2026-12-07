import argparse
import statistics

from webdevo.config import DATA_DIR, DAYS
from webdevo.parser import load_all
from webdevo.plan import build_plan
from webdevo.planner import partition_greedy, partition_optimal

METRICS = {"words": lambda c: c.word_count, "chars": lambda c: c.char_count}
ALGOS = {"greedy": partition_greedy, "optimal": partition_optimal}


def summarize(values: list[int]) -> str:
    mean = statistics.fmean(values)
    lo, hi = min(values), max(values)
    cv = statistics.pstdev(values) / mean
    return f"min {lo:>7,} ({lo / mean - 1:+.1%})  max {hi:>7,} ({hi / mean - 1:+.1%})  stdev {cv:.1%}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", action="store_true", help="print every day")
    ap.add_argument("--metric", choices=METRICS, default="words")
    ap.add_argument("--algo", choices=ALGOS, default="optimal")
    args = ap.parse_args()

    chapters = [c for b in load_all(DATA_DIR) for c in b.chapters]

    for planned_by, weight in METRICS.items():
        for algo_name, algo in ALGOS.items():
            plan = build_plan(chapters, DAYS, weight, algo)
            print(f"planned by {planned_by:<5} / {algo_name}")
            for measured, m in METRICS.items():
                vals = [sum(m(c) for c in d.chapters) for d in plan]
                print(f"   measured in {measured:<5} {summarize(vals)}")
            print()

    if args.table:
        plan = build_plan(chapters, DAYS, METRICS[args.metric], ALGOS[args.algo])
        print(f"{'Day':>3}  {'Reading':<20}{'Ch':>3}{'Words':>8}{'Chars':>9}")
        for d in plan:
            print(f"{d.number:>3}  {d.label:<20}{len(d.chapters):>3}{d.word_count:>8,}{d.char_count:>9,}")


if __name__ == "__main__":
    main()