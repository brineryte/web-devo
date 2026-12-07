from webdevo.config import DATA_DIR, DAYS
from webdevo.parser import load_all


def main() -> None:
    books = load_all(DATA_DIR)
    chapters = [c for b in books for c in b.chapters]
    total_words = sum(c.word_count for c in chapters)

    print(f"{len(books)} books, {len(chapters)} chapters, {total_words:,} words")
    print(f"Target per day over {DAYS} days: {total_words / DAYS:,.0f} words\n")

    for b in books:
        nums = [c.number for c in b.chapters]
        assert nums == list(range(1, len(nums) + 1)), f"{b.info.code}: chapter gap {nums}"

    counts = {b.info.code: len(b.chapters) for b in books}
    assert counts["GEN"] == 50, counts["GEN"]
    assert counts["PSA"] == 150, counts["PSA"]
    assert len(chapters) == 1189, f"expected 1189 chapters, got {len(chapters)}"

    ranked = sorted(chapters, key=lambda c: c.word_count)
    print("Shortest:", [(c.ref.book_code, c.number, c.word_count) for c in ranked[:3]])
    print("Longest: ", [(c.ref.book_code, c.number, c.word_count) for c in ranked[-3:]])

    dangling = [
        (c.ref, p.style)
        for c in chapters for p in c.paragraphs for s in p.segments
        if s.verse and not s.text
    ]
    print(f"\nVerse markers with no text on the same line: {len(dangling)}")
    for item in dangling[:10]:
        print("  ", item)


if __name__ == "__main__":
    main()