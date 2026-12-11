import re
from dataclasses import dataclass

from .books import BOOK_BY_CODE

_REF = re.compile(r"([A-Z0-9]{3}) (\d+)(?:-(\d+))?(?::(\d+)(?:-(\d+))?)?")


@dataclass(frozen=True)
class ReadingRef:
    """One passage in one book: whole chapters, or a verse range in one chapter."""
    book: str
    first_chapter: int
    last_chapter: int
    first_verse: int | None = None
    last_verse: int | None = None

    def __post_init__(self) -> None:
        if self.book not in BOOK_BY_CODE:
            raise ValueError(f"unknown book code {self.book!r}")
        if self.first_chapter > self.last_chapter:
            raise ValueError(f"{self.book}: chapter range is backwards")
        if (self.first_verse is None) != (self.last_verse is None):
            raise ValueError(f"{self.book}: need both verse bounds or neither")
        if self.first_verse is not None:
            if self.first_chapter != self.last_chapter:
                raise ValueError(f"{self.book}: verse ranges must stay in one chapter")
            if self.first_verse > self.last_verse:
                raise ValueError(f"{self.book}: verse range is backwards")

    @property
    def is_partial(self) -> bool:
        return self.first_verse is not None

    def __str__(self) -> str:
        """Canonical form; round-trips through parse_ref."""
        s = f"{self.book} {self.first_chapter}"
        if self.last_chapter != self.first_chapter:
            s += f"-{self.last_chapter}"
        if self.first_verse is not None:
            s += f":{self.first_verse}"
            if self.last_verse != self.first_verse:
                s += f"-{self.last_verse}"
        return s

    def label(self) -> str:
        """Display form: 'Matt 1:1-17'."""
        return str(self).replace(self.book, BOOK_BY_CODE[self.book].abbr, 1)


def parse_ref(s: str) -> ReadingRef:
    m = _REF.fullmatch(s.strip())
    if not m:
        raise ValueError(f"bad reference {s!r}")
    code, c1, c2, v1, v2 = m.groups()
    if v1 is None:
        return ReadingRef(code, int(c1), int(c2 or c1))
    if c2 is not None:
        raise ValueError(f"bad reference {s!r}: verses with a chapter range")
    return ReadingRef(code, int(c1), int(c1), int(v1), int(v2 or v1))