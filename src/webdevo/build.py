import re
import uuid
from html import escape
from itertools import groupby
from pathlib import Path

from ebooklib import epub

from .config import AUTHOR, DATA_DIR, OUTPUT_DIR
from .parser import load_all
from .plan import Day, resolve
from .planspec import PlanSpec
from .render import CSS, render_day


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def _toc(pairs: list[tuple[Day, epub.EpubHtml]]) -> list:
    """Flat if no day has a group, otherwise nested by group (all-or-nothing)."""
    if all(day.group is None for day, _ in pairs):
        return [item for _, item in pairs]
    toc = []
    for group, chunk in groupby(pairs, key=lambda p: p[0].group):
        items = [item for _, item in chunk]
        toc.append((epub.Section(group, href=items[0].file_name), items))
    return toc


def build(spec: PlanSpec, out_path: Path | None = None) -> Path:
    books = load_all(DATA_DIR)
    labels = {b.info.code: b.chapter_label for b in books}
    days = resolve(spec, books)

    book = epub.EpubBook()
    book.set_identifier(str(uuid.uuid5(uuid.NAMESPACE_URL, f"webdevo/{spec.title}")))
    book.set_title(spec.title)
    book.set_language("en")
    book.add_author(AUTHOR)

    css = epub.EpubItem(uid="style", file_name="style/main.css", media_type="text/css", content=CSS)
    book.add_item(css)

    credit = f"<p>{escape(spec.credit)}</p>" if spec.credit else ""
    title_page = epub.EpubHtml(title=spec.title, file_name="title.xhtml", lang="en")
    title_page.content = f"<h1>{escape(spec.title)}</h1><p>World English Bible</p>{credit}"
    title_page.add_item(css)
    book.add_item(title_page)

    pairs = []
    for day in days:
        item = epub.EpubHtml(title=day.title, file_name=f"day{day.number:03d}.xhtml", lang="en")
        item.content = render_day(day, labels)
        item.add_item(css)
        book.add_item(item)
        pairs.append((day, item))

    book.toc = _toc(pairs)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = [title_page, "nav", *(item for _, item in pairs)]

    OUTPUT_DIR.mkdir(exist_ok=True)
    out = out_path or OUTPUT_DIR / f"{slugify(spec.title)}.epub"
    epub.write_epub(str(out), book)
    print(f"Wrote {out} ({len(days)} days)")
    return out