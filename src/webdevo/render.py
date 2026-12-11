from html import escape

from .models import Paragraph
from .plan import Day

# USFM paragraph marker -> CSS class. Unknown styles fall back to plain prose.
STYLE_CLASS = {
    "p": "p",
    "m": "m", "nb": "m", "pm": "m", "pmo": "m", "pmc": "m",
    "mi": "pi", "pi": "pi", "pi1": "pi", "pi2": "pi", "pi3": "pi",
    "q": "q1", "q1": "q1", "qr": "q1", "qc": "q1",
    "q2": "q2",
    "q3": "q3", "q4": "q3",
    "li": "li", "li1": "li", "li2": "li", "li3": "li",
    "d": "d",
    "sp": "sp",
}

CSS = """\
body { margin: 0; padding: 0 0.5em; line-height: 1.4; }
h1 { font-size: 1.5em; text-align: center; margin: 1em 0 1.25em; }
h2 { font-size: 1.2em; font-weight: bold; text-align: center;
     letter-spacing: 0.05em; margin: 1.75em 0 0.75em; page-break-after: avoid; }
p { margin: 0; }
p.p { text-indent: 1.25em; }
p.m { text-indent: 0; }
p.pi { margin-left: 1em; text-indent: 1em; }
h2 + p { text-indent: 0; }
p.q1 { margin: 0.35em 0 0 2em; text-indent: -1em; }
p.q2 { margin: 0 0 0 3em; text-indent: -1em; }
p.q3 { margin: 0 0 0 4em; text-indent: -1em; }
p.li { margin-left: 1.5em; text-indent: -1em; }
p.d { font-style: italic; text-align: center; margin: 0.5em 0; }
p.sp { font-style: italic; font-size: 0.9em; margin: 0.9em 0 0.2em; }
p.idx { text-indent: 0; line-height: 1.8; }
sup.v { font-size: 0.65em; font-weight: bold; vertical-align: super;
        line-height: 0; margin-right: 0.2em; }
"""


def _text(s: str) -> str:
    # Escapes & < > so the XHTML stays well-formed.
    return escape(s, quote=False)


def render_paragraph(para: Paragraph) -> str:
    pieces = []
    for seg in para.segments:
        sup = f'<sup class="v">{_text(seg.verse)}</sup>' if seg.verse else ""
        pieces.append(sup + _text(seg.text))
    css_class = STYLE_CLASS.get(para.style, "p")
    return f'<p class="{css_class}">{" ".join(pieces)}</p>'


def chapter_anchor(book_code: str, number: int) -> str:
    return f"{book_code}-{number}"


def render_day(day: Day, labels: dict[str, str], anchors: bool = False) -> str:
    """Return the <body> contents for one day. With `anchors`, each chapter
    heading gets an id like 'GEN-1' (only valid when no chapter is split
    across days). `labels` maps a book code to
    its chapter label ('Psalm' for PSA, otherwise the book name)."""
    out = [f"<h1>{_text(day.title)}</h1>"]
    for ch in day.chapters:
        heading = f"{labels[ch.book_code].upper()} {ch.number}"
        if ch.span:
            heading += f":{ch.span}"
        attr = f' id="{chapter_anchor(ch.book_code, ch.number)}"' if anchors else ""
        out.append(f"<h2{attr}>{_text(heading)}</h2>")
        out.extend(render_paragraph(p) for p in ch.paragraphs)
    return "\n".join(out)