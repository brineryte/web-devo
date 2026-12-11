from dataclasses import dataclass
from typing import Callable

from .books import BOOK_BY_CODE
from .excerpt import slice_chapter
from .models import Book, Chapter
from .planner import partition_optimal
from .planspec import PlanDay, PlanSpec, refs_from_chapters
from .refs import ReadingRef


def range_label(chapters: list[Chapter]) -> str:
    """'Gen 1-6', 'Gen 50', or 'Exod 38 - Lev 3'."""
    first, last = chapters[0], chapters[-1]
    a = BOOK_BY_CODE[first.book_code].abbr
    if first.book_code != last.book_code:
        b = BOOK_BY_CODE[last.book_code].abbr
        return f"{a} {first.number} - {b} {last.number}"
    if first.number == last.number:
        return f"{a} {first.number}"
    return f"{a} {first.number}-{last.number}"


@dataclass
class Day:
    number: int                        # 1-based position in the whole plan (file names)
    chapters: list[Chapter]            # may include partial chapters (span set)
    label: str = ""
    group: str | None = None
    name: str = ""                     # 'Day 12' or 'Month 1, Day 1'

    def __post_init__(self) -> None:
        if not self.label:
            self.label = range_label(self.chapters)
        if not self.name:
            self.name = f"Day {self.number}"

    @property
    def title(self) -> str:
        return f"{self.name}: {self.label}"

    @property
    def word_count(self) -> int:
        return sum(c.word_count for c in self.chapters)

    @property
    def char_count(self) -> int:
        return sum(c.char_count for c in self.chapters)


# --- Path 1: optimize, then (usually) freeze ----------------------------------

def build_plan(
    chapters: list[Chapter],
    days: int,
    weight: Callable[[Chapter], int] = lambda c: c.char_count,
    partition=partition_optimal,
) -> list[Day]:
    ranges = partition([weight(c) for c in chapters], days)
    return [Day(i + 1, chapters[a:b]) for i, (a, b) in enumerate(ranges)]


def freeze(days: list[Day], title: str) -> PlanSpec:
    return PlanSpec(title, "range", [PlanDay(refs_from_chapters(d.chapters)) for d in days])


# --- Path 2: any PlanSpec (frozen or Navigators) -> Days with text -------------

def resolve_ref(ref: ReadingRef, book: Book) -> list[Chapter]:
    by_num = {c.number: c for c in book.chapters}
    out = []
    for n in range(ref.first_chapter, ref.last_chapter + 1):
        if n not in by_num:
            raise ValueError(f"{ref}: {book.info.name} has no chapter {n}")
        ch = by_num[n]
        if ref.is_partial:
            ch = slice_chapter(ch, ref.first_verse, ref.last_verse)
        out.append(ch)
    return out


def resolve(spec: PlanSpec, books: list[Book]) -> list[Day]:
    by_code = {b.info.code: b for b in books}
    days: list[Day] = []
    in_group: dict[str | None, int] = {}
    for i, pd in enumerate(spec.days, 1):
        if not pd.readings:
            raise ValueError(f"day {i} has no readings")
        chapters = [c for r in pd.readings for c in resolve_ref(r, by_code[r.book])]
        if spec.label_style == "list":
            label = "; ".join(r.label() for r in pd.readings)
        else:
            label = range_label(chapters)
        in_group[pd.group] = in_group.get(pd.group, 0) + 1
        name = f"{pd.group}, Day {in_group[pd.group]}" if pd.group else f"Day {i}"
        days.append(Day(i, chapters, label, pd.group, name))
    return days