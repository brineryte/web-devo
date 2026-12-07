import re
from pathlib import Path

from .books import BOOKS, BookInfo
from .models import Book, Chapter, Paragraph, Segment

# --- Marker classification (extend after running the survey) -----------------

# Markers that start a new block of text we want to keep.
PARAGRAPH_STYLES = {
    "p", "m", "mi", "nb", "pi", "pi1", "pi2", "pi3", "pm", "pmo", "pmc",
    "q", "q1", "q2", "q3", "q4", "qr", "qc", "li", "li1", "li2", "li3",
    "d", "sp",
}

# Paragraph styles that are labels, never containers for verses. After one of
# these, the next \v starts a fresh paragraph instead of joining the label.
STANDALONE = {"sp", "d"}

# Markers whose text we deliberately discard.
IGNORED = {
    "id", "ide", "usfm", "h", "toc1", "toc2", "toc3", "mt", "mt1", "mt2",
    "mt3", "ms", "ms1", "ms2", "s", "s1", "s2", "r", "mr", "b", "rem",
}

# Fail at import time if a marker is classified twice. In the if/elif chain
# below, the first match wins, so a duplicate would be silent dead code.
assert not (PARAGRAPH_STYLES & IGNORED), PARAGRAPH_STYLES & IGNORED
assert STANDALONE <= PARAGRAPH_STYLES, STANDALONE - PARAGRAPH_STYLES

# Inline character styles: drop the markers, keep the text between them.
_INLINE_STYLES = "wj|nd|add|qt|tl|sc|bd|it|em|bk|pn|qs|sig|ord|dc"

# --- Cleaning -----------------------------------------------------------------

_FOOTNOTE = re.compile(r"\\f\s.*?\\f\*", re.DOTALL)
_XREF = re.compile(r"\\x\s.*?\\x\*", re.DOTALL)
# \w word|strong="H123"\w*   (also \+w when nested inside another style)
_WORD = re.compile(r"\\\+?w\s+([^|\\]*)(?:\|[^\\]*)?\\\+?w\*")
_INLINE = re.compile(rf"\\\+?(?:{_INLINE_STYLES})(?:\*|\s)")


def clean(raw: str) -> str:
    """Strip footnotes, cross-refs, Strong's markup, and inline styles.

    Order matters: footnotes contain nested markers, so they go first.
    """
    text = _FOOTNOTE.sub("", raw)
    text = _XREF.sub("", text)
    text = _WORD.sub(r"\1", text)
    text = _INLINE.sub("", text)
    return text


# --- Tokenizing ---------------------------------------------------------------

_TOKEN = re.compile(r"\\([A-Za-z]+\d*)(?=\s|$)")
_VERSE = re.compile(r"(\d+[a-z]?(?:-\d+[a-z]?)?)(?:\s+(.*))?")


def tokenize(text: str):
    """Yield (marker, body) pairs. Body has whitespace normalized."""
    parts = _TOKEN.split(text)
    # parts = [pre-text, marker1, body1, marker2, body2, ...]
    for i in range(1, len(parts), 2):
        yield parts[i], " ".join(parts[i + 1].split())


# --- Parsing ------------------------------------------------------------------

def parse_text(raw: str, info: BookInfo, source: str = "<string>") -> Book:
    book = Book(info=info, chapter_label=info.name)
    chapter: Chapter | None = None
    para: Paragraph | None = None

    def require_chapter(marker: str) -> Chapter:
        if chapter is None:
            raise ValueError(f"{source}: \\{marker} before any \\c")
        return chapter

    for marker, body in tokenize(clean(raw)):
        if "\\" in body or "|" in body:
            raise ValueError(f"{source}: leftover markup after \\{marker}: {body[:80]!r}")

        if marker == "c":
            if not re.fullmatch(r"\d+", body):
                raise ValueError(f"{source}: bad chapter number {body!r}")
            chapter = Chapter(book_code=info.code, number=int(body))
            book.chapters.append(chapter)
            para = None

        elif marker == "cl":
            if chapter is None:          # book-level label, e.g. "Psalm"
                book.chapter_label = body

        elif marker == "v":
            ch = require_chapter(marker)
            m = _VERSE.fullmatch(body)
            if not m:
                raise ValueError(f"{source}: bad verse marker {body!r}")
            text = m.group(2) or ""
            if not text:
                continue                 # verse omitted in this text base (e.g. Acts 8:37)
            if para is None:             # verse with no open paragraph
                para = Paragraph(style="p")
                ch.paragraphs.append(para)
            para.segments.append(Segment(text=text, verse=m.group(1)))

        elif marker in PARAGRAPH_STYLES:
            ch = require_chapter(marker)
            para = Paragraph(style=marker)
            ch.paragraphs.append(para)
            if body:
                para.segments.append(Segment(text=body))
            if marker in STANDALONE:
                para = None              # labels never contain verses

        elif marker in IGNORED:
            continue

        else:
            raise ValueError(f"{source}: unknown marker \\{marker}")

    # Markers like a trailing \p or \q1 leave empty paragraphs behind.
    for ch in book.chapters:
        ch.paragraphs = [p for p in ch.paragraphs if p.segments]

    return book


def find_book_file(data_dir: Path, code: str) -> Path:
    matches = sorted(data_dir.rglob(f"*-{code}eng-web.usfm"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected exactly one file for {code} in {data_dir}, found {len(matches)}"
        )
    return matches[0]


def parse_book(path: Path, info: BookInfo) -> Book:
    # utf-8-sig tolerates a BOM; a wrong encoding raises instead of corrupting text.
    raw = path.read_text(encoding="utf-8-sig")
    return parse_text(raw, info, source=path.name)


def load_all(data_dir: Path) -> list[Book]:
    return [parse_book(find_book_file(data_dir, b.code), b) for b in BOOKS]