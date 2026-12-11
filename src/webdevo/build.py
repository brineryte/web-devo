import re
import uuid
from html import escape
from itertools import groupby
from pathlib import Path

from ebooklib import epub

from .cover import make_cover
from .config import AUTHOR, DATA_DIR, OUTPUT_DIR
from .parser import load_all
from .plan import Day, resolve
from .planspec import PlanSpec
from .books import BOOKS
from .render import CSS, chapter_anchor, render_day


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


def _by_book(days: list[Day], labels: dict[str, str], css: epub.EpubItem):
    """Dual-TOC pieces for whole-chapter plans: an in-spine page plus TOC tree."""
    where: dict[str, list[tuple[int, str]]] = {}
    for day in days:
        for ch in day.chapters:
            where.setdefault(ch.book_code, []).append((day.number, ch.number))
    body = ["<h1>Read by Book</h1>"]
    sections = []
    for info in BOOKS:
        chapters = where.get(info.code)
        if not chapters:
            continue
        links = [
            (f"day{d:03d}.xhtml#{chapter_anchor(info.code, n)}", f"{info.name} {n}", f"{info.code}-{n}")
            for d, n in chapters
        ]
        body.append(f"<h2>{escape(info.name.upper())}</h2>")
        body.append("<p class=\"idx\">" + " ".join(
            f'<a href="{h}">{n}</a>' for (h, _, _), (_, n) in zip(links, chapters)) + "</p>")
        sections.append((
            epub.Section(info.name, href=links[0][0]),
            [epub.Link(h, t, f"book-{u}") for h, t, u in links],
        ))
    page = epub.EpubHtml(title="Read by Book", file_name="books.xhtml", lang="en")
    page.content = "\n".join(body)
    page.add_item(css)
    return page, sections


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
    book.set_cover("cover.jpg", make_cover(spec.title, f"{len(days)} Days", spec.label_style))

    credit = f"<p>{escape(spec.credit)}</p>" if spec.credit else ""
    title_page = epub.EpubHtml(title=spec.title, file_name="title.xhtml", lang="en")
    title_page.content = f"<h1>{escape(spec.title)}</h1><p>World English Bible</p>{credit}"
    title_page.add_item(css)
    book.add_item(title_page)

    dual = spec.label_style == "range"
    pairs = []
    for day in days:
        item = epub.EpubHtml(title=day.title, file_name=f"day{day.number:03d}.xhtml", lang="en")
        item.content = render_day(day, labels, anchors=dual)
        item.add_item(css)
        book.add_item(item)
        pairs.append((day, item))

    extra = []
    if dual:
        books_page, book_sections = _by_book(days, labels, css)
        book.add_item(books_page)
        extra = [books_page]
        day_items = [item for _, item in pairs]
        book.toc = [
            (epub.Section("Read by Day", href=day_items[0].file_name), day_items),
            (epub.Section("Read by Book", href=books_page.file_name), book_sections),
        ]
    else:
        book.toc = _toc(pairs)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = [title_page, "nav", *extra, *(item for _, item in pairs)]

    OUTPUT_DIR.mkdir(exist_ok=True)
    out = out_path or OUTPUT_DIR / f"{slugify(spec.title)}.epub"
    epub.write_epub(str(out), book)
    print(f"Wrote {out} ({len(days)} days)")
    return out