from dataclasses import dataclass, field

from .books import BookInfo


@dataclass(frozen=True)
class ChapterRef:
    """Lightweight pointer to a chapter. The planner works with these."""
    book_code: str
    chapter: int


@dataclass
class Segment:
    text: str
    verse: str | None = None   # set only where a verse begins


@dataclass
class Paragraph:
    style: str                 # USFM marker name: "p", "q1", "q2", "d", ...
    segments: list[Segment] = field(default_factory=list)


@dataclass
class Chapter:
    book_code: str
    number: int
    paragraphs: list[Paragraph] = field(default_factory=list)
    span: str | None = None  # set only for partial chapters, e.g. "1–17"

    @property
    def ref(self) -> ChapterRef:
        return ChapterRef(self.book_code, self.number)

    def _texts(self):
        for para in self.paragraphs:
            for seg in para.segments:
                yield seg.text

    @property
    def word_count(self) -> int:
        return sum(len(t.split()) for t in self._texts())

    @property
    def char_count(self) -> int:
        return sum(len(t) for t in self._texts())


@dataclass
class Book:
    info: BookInfo
    chapter_label: str         # "Psalm" for Psalms, otherwise the book name
    chapters: list[Chapter] = field(default_factory=list)