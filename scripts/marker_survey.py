import re
from collections import Counter

from webdevo.books import BOOKS
from webdevo.config import DATA_DIR
from webdevo.parser import find_book_file

MARKER = re.compile(r"\\(\+?)([A-Za-z]+\d*)(\*?)")


def main() -> None:
    counts: Counter[str] = Counter()
    first_seen: dict[str, str] = {}
    for book in BOOKS:
        text = find_book_file(DATA_DIR, book.code).read_text(encoding="utf-8-sig")
        for m in MARKER.finditer(text):
            key = f"\\{m.group(1)}{m.group(2)}{m.group(3)}"
            counts[key] += 1
            first_seen.setdefault(key, book.code)

    for key, n in counts.most_common():
        print(f"{key:<12}{n:>8}   first seen in {first_seen[key]}")


if __name__ == "__main__":
    main()