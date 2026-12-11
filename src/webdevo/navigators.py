import re

from .books import BOOKS, SINGLE_CHAPTER
from .planspec import PlanDay, PlanSpec
from .refs import ReadingRef

TITLE = "Navigators Bible Reading Plan"
CREDIT = (
    "Reading plan \u00a92005 by The Navigators. All Rights Reserved. "
    "Adapted from The Discipleship Journal Bible Reading Plan. "
    "Permission is granted to reprint unlimited copies for non-commercial use. "
    "Original at navlink.org/bible-reading-plan."
)

_NAME_TO_CODE = {b.name: b.code for b in BOOKS} | {"Song of Songs": "SNG"}
_MONTH_DAY = re.compile(r"Month (\d+), Day (\d+)\.")
_READING = re.compile(
    r"((?:[123] )?[A-Za-z]+(?: [A-Za-z]+)*) (\d+)(?: to (\d+))?(?:, (\d+) to (\d+))?\."
)


def parse_reading(line: str, n: int = 0) -> ReadingRef:
    m = _READING.fullmatch(line)
    if not m:
        raise ValueError(f"line {n}: can't parse {line!r}")
    name, a, b, v1, v2 = m.groups()
    code = _NAME_TO_CODE.get(name)
    if code is None:
        raise ValueError(f"line {n}: unknown book {name!r}")
    if v1 is not None:                         # "Matthew 1, 1 to 17."
        if b is not None:
            raise ValueError(f"line {n}: chapter range plus verses: {line!r}")
        return ReadingRef(code, int(a), int(a), int(v1), int(v2))
    if code in SINGLE_CHAPTER and b is not None:   # "Jude 1 to 7." means verses
        return ReadingRef(code, 1, 1, int(a), int(b))
    return ReadingRef(code, int(a), int(b or a))


def parse_navigators(text: str) -> PlanSpec:
    expected = iter((mo, d) for mo in range(1, 13) for d in range(1, 26))
    days: list[PlanDay] = []
    started = False
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not started:
            started = line == "List of Daily Readings"
            continue
        if not line:
            continue
        if line.startswith(("\u00a9", "Reprints")):
            break
        m = _MONTH_DAY.fullmatch(line)
        if m:
            got = (int(m[1]), int(m[2]))
            if got != next(expected, None):
                raise ValueError(f"line {n}: unexpected header {line!r}")
            days.append(PlanDay([], group=f"Month {got[0]}"))
        elif not days:
            raise ValueError(f"line {n}: reading before any Month/Day header")
        else:
            days[-1].readings.append(parse_reading(line, n))

    if not started:
        raise ValueError("never found the 'List of Daily Readings' heading")
    if len(days) != 300:
        raise ValueError(f"expected 300 days, found {len(days)}")
    bad = [i for i, d in enumerate(days, 1) if len(d.readings) != 4]
    if bad:
        raise ValueError(f"days without exactly 4 readings: {bad[:10]}")
    return PlanSpec(TITLE, "list", days, CREDIT)