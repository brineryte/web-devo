from dataclasses import dataclass
from typing import Callable

from .books import BOOK_BY_CODE
from .models import Chapter
from .planner import partition_optimal


@dataclass
class Day:
    number: int
    chapters: list[Chapter]

    @property
    def label(self) -> str:
        """'Gen 1-6', 'Gen 50', or 'Exod 38 - Lev 3'."""
        first, last = self.chapters[0], self.chapters[-1]
        a = BOOK_BY_CODE[first.book_code].abbr
        if first.book_code != last.book_code:
            b = BOOK_BY_CODE[last.book_code].abbr
            return f"{a} {first.number} - {b} {last.number}"
        if first.number == last.number:
            return f"{a} {first.number}"
        return f"{a} {first.number}-{last.number}"

    @property
    def word_count(self) -> int:
        return sum(c.word_count for c in self.chapters)

    @property
    def char_count(self) -> int:
        return sum(c.char_count for c in self.chapters)


def build_plan(
    chapters: list[Chapter],
    days: int,
    weight: Callable[[Chapter], int] = lambda c: c.char_count,
    partition=partition_optimal,
) -> list[Day]:
    ranges = partition([weight(c) for c in chapters], days)
    return [Day(i + 1, chapters[a:b]) for i, (a, b) in enumerate(ranges)]