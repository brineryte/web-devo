import pytest

from webdevo.excerpt import slice_chapter
from webdevo.models import Chapter, Paragraph, Segment
from webdevo.navigators import parse_reading
from webdevo.refs import parse_ref
from webdevo.planspec import PlanDay, PlanSpec, load_spec, refs_from_chapters, save_spec


@pytest.mark.parametrize("s", ["GEN 1-7", "PSA 18:1-24", "PSA 117", "1SA 5", "JUD 1:1-7", "MAT 4:12"])
def test_ref_round_trip(s):
    assert str(parse_ref(s)) == s


@pytest.mark.parametrize("line, expected", [
    ("Matthew 1, 1 to 17.", "MAT 1:1-17"),
    ("Genesis 1 to 2.", "GEN 1-2"),
    ("Psalms 1.", "PSA 1"),
    ("Philemon 12 to 25.", "PHM 1:12-25"),     # single-chapter book: verses
    ("Jonah 1 to 4.", "JON 1-4"),              # multi-chapter book: chapters
    ("Song of Songs 4, 8 to 16.", "SNG 4:8-16"),
    ("1 Corinthians 15, 29 to 58.", "1CO 15:29-58"),
])
def test_parse_reading(line, expected):
    assert str(parse_reading(line)) == expected


def test_unknown_book_raises():
    with pytest.raises(ValueError):
        parse_reading("Hezekiah 1.")


def _chapter():
    return Chapter("SNG", 4, [
        Paragraph("sp", [Segment("Beloved")]),
        Paragraph("q1", [Segment("a", "1")]),
        Paragraph("q2", [Segment("a-cont")]),
        Paragraph("q1", [Segment("b", "2")]),
        Paragraph("sp", [Segment("Shulammite")]),
        Paragraph("q1", [Segment("c", "3")]),
    ])


def test_slice_keeps_labels_with_the_following_verse():
    ch = _chapter()
    first = slice_chapter(ch, 1, 2)
    assert [p.segments[0].text for p in first.paragraphs] == ["Beloved", "a", "a-cont", "b"]
    assert first.span == "1–2"
    second = slice_chapter(ch, 3, 3)
    assert [p.segments[0].text for p in second.paragraphs] == ["Shulammite", "c"]
    assert second.span == "3"


def test_whole_chapter_is_returned_unchanged():
    ch = _chapter()
    assert slice_chapter(ch, 1, 3) is ch
    assert ch.span is None


def test_slice_past_end_of_chapter_raises():
    with pytest.raises(ValueError):
        slice_chapter(_chapter(), 3, 9)


def test_refs_from_chapters_groups_by_book():
    chapters = [Chapter("EXO", 38), Chapter("EXO", 39), Chapter("EXO", 40), Chapter("LEV", 1), Chapter("LEV", 2)]
    assert [str(r) for r in refs_from_chapters(chapters)] == ["EXO 38-40", "LEV 1-2"]


def test_spec_save_load_round_trip(tmp_path):
    spec = PlanSpec("T", "list", [
        PlanDay([parse_ref("MAT 1:1-17"), parse_ref("GEN 1-2")], "Month 1"),
        PlanDay([parse_ref("PSA 2")], "Month 1"),
    ], credit="© someone")
    path = tmp_path / "p.json"
    save_spec(spec, path)
    assert load_spec(path) == spec