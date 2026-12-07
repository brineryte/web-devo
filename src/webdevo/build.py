import uuid

from ebooklib import epub

from .config import AUTHOR, DATA_DIR, DAYS, OUTPUT_DIR, OUTPUT_FILE, TITLE
from .parser import load_all
from .plan import build_plan
from .render import CSS, render_day


def build() -> None:
    books = load_all(DATA_DIR)
    labels = {b.info.code: b.chapter_label for b in books}
    chapters = [c for b in books for c in b.chapters]
    plan = build_plan(chapters, DAYS)

    book = epub.EpubBook()
    # Stable ID: rebuilding the file must not look like a different book to readers.
    book.set_identifier(str(uuid.uuid5(uuid.NAMESPACE_URL, f"webdevo/{TITLE}")))
    book.set_title(TITLE)
    book.set_language("en")
    book.add_author(AUTHOR)

    css = epub.EpubItem(
        uid="style", file_name="style/main.css", media_type="text/css", content=CSS
    )
    book.add_item(css)

    title_page = epub.EpubHtml(title=TITLE, file_name="title.xhtml", lang="en")
    title_page.content = f"<h1>{TITLE}</h1><p>World English Bible</p>"
    title_page.add_item(css)
    book.add_item(title_page)

    day_items = []
    for day in plan:
        item = epub.EpubHtml(
            title=f"Day {day.number}: {day.label}",
            file_name=f"day{day.number:03d}.xhtml",
            lang="en",
        )
        item.content = render_day(day, labels)
        item.add_item(css)
        book.add_item(item)
        day_items.append(item)

    book.toc = day_items                      # flat: one entry per day
    book.add_item(epub.EpubNcx())             # legacy TOC, for older readers
    book.add_item(epub.EpubNav())             # EPUB3 navigation document
    book.spine = [title_page, "nav", *day_items]

    OUTPUT_DIR.mkdir(exist_ok=True)
    out = OUTPUT_DIR / OUTPUT_FILE
    epub.write_epub(str(out), book)
    print(f"Wrote {out} ({len(plan)} days)")


if __name__ == "__main__":
    build()