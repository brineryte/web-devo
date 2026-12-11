import argparse
import statistics
from collections import Counter
from pathlib import Path

from webdevo.config import DATA_DIR
from webdevo.excerpt import verse_bounds
from webdevo.parser import load_all
from webdevo.plan import resolve
from webdevo.planspec import load_spec


def verses(chapters):
    for c in chapters:
        for p in c.paragraphs:
            for s in p.segments:
                if s.verse:
                    lo, hi = verse_bounds(s.verse)
                    for v in range(lo, hi + 1):
                        yield (c.book_code, c.number, v)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", type=Path)
    args = ap.parse_args()

    books = load_all(DATA_DIR)
    all_chapters = [c for b in books for c in b.chapters]
    days = resolve(load_spec(args.plan), books)

    expected = Counter(verses(all_chapters))
    seen = Counter(verses(c for d in days for c in d.chapters))
    missing = expected - seen
    extra = seen - expected
    dupes = {k: n for k, n in seen.items() if n > 1}

    print(f"{len(days)} days; verses in Bible {sum(expected.values()):,}, in plan {sum(seen.values()):,}")
    for name, items in (("MISSING", sorted(missing)), ("NOT IN BIBLE", sorted(extra)), ("DUPLICATED", sorted(dupes))):
        print(f"{name}: {len(items)}", items[:10])

    bible_words = sum(c.word_count for c in all_chapters)
    plan_words = sum(d.word_count for d in days)
    print(f"words: bible {bible_words:,}, plan {plan_words:,} -> {'OK' if bible_words == plan_words else 'MISMATCH'}")

    w = [d.word_count for d in days]
    mean = statistics.fmean(w)
    print(f"per day: min {min(w):,} ({min(w)/mean-1:+.0%})  mean {mean:,.0f}  max {max(w):,} ({max(w)/mean-1:+.0%})")


if __name__ == "__main__":
    main()