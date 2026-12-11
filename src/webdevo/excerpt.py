import re

from .models import Chapter, Paragraph
from .parser import STANDALONE

_BOUNDS = re.compile(r"(\d+)[a-z]?(?:-(\d+)[a-z]?)?")


def verse_bounds(verse: str) -> tuple[int, int]:
    """'3' -> (3, 3); '1-2' -> (1, 2); '3a' -> (3, 3)."""
    m = _BOUNDS.fullmatch(verse)
    if not m:
        raise ValueError(f"unparseable verse {verse!r}")
    lo = int(m.group(1))
    return lo, int(m.group(2) or lo)


def slice_chapter(ch: Chapter, first: int, last: int) -> Chapter:
    """Return the part of `ch` covering verses first..last.

    Whole chapters are returned unchanged (span stays None).
    """
    # Pass 1: decide which verse each segment belongs to.
    #  - unnumbered text follows the verse before it (poetry continuation lines)
    #  - labels (sp, d) and text before verse 1 belong to the verse that follows
    owner: dict[tuple[int, int], tuple[int, int]] = {}
    pending: list[tuple[int, int]] = []
    current: tuple[int, int] | None = None
    for pi, para in enumerate(ch.paragraphs):
        for si, seg in enumerate(para.segments):
            key = (pi, si)
            if seg.verse:
                current = verse_bounds(seg.verse)
                for k in pending:
                    owner[k] = current
                pending.clear()
                owner[key] = current
            elif current is None or para.style in STANDALONE:
                pending.append(key)
            else:
                owner[key] = current
    if current is None:
        raise ValueError(f"{ch.ref}: chapter has no verses")
    for k in pending:                      # trailing label: stays with the last verse
        owner[k] = current

    lo_all = min(lo for lo, _ in owner.values())
    hi_all = max(hi for _, hi in owner.values())
    if last > hi_all:
        raise ValueError(f"{ch.ref}: plan wants through verse {last}, chapter ends at {hi_all}")
    if first <= lo_all and last >= hi_all:
        return ch

    # Pass 2: keep what's inside the range.
    paragraphs = []
    for pi, para in enumerate(ch.paragraphs):
        kept = []
        for si, seg in enumerate(para.segments):
            lo, hi = owner[(pi, si)]
            if first <= lo and hi <= last:
                kept.append(seg)
            elif hi >= first and lo <= last:
                raise ValueError(f"{ch.ref}: verse {seg.verse} straddles the {first}-{last} boundary")
        if kept:
            paragraphs.append(Paragraph(para.style, kept))
    if not paragraphs:
        raise ValueError(f"{ch.ref}: verses {first}-{last} matched nothing")

    span = str(first) if first == last else f"{first}–{last}"
    return Chapter(ch.book_code, ch.number, paragraphs, span=span)