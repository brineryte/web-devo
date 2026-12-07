from webdevo.books import BOOK_BY_CODE
from webdevo.parser import clean, parse_text

GEN_1_1 = r'''\w In|strong="H8064"\w* \w the|strong="H1254"\w* \w beginning|strong="H7225"\w*, \w God|strong="H8064"\w*\f + \fr 1:1 \ft The Hebrew word rendered “God” is “\+wh אֱלֹהִ֑ים\+wh*” (Elohim).\f* \w created|strong="H1254"\w* \w the|strong="H1254"\w* \w heavens|strong="H8064"\w* \w and|strong="H8064"\w* \w the|strong="H1254"\w* \w earth|strong="H8064"\w*.'''

PSALM = r'''
\id PSA World English Bible (WEB)
\h Psalms
\cl Psalm
\c 1
\ms1 BOOK 1
\q1
\v 1 Blessed \w is|strong="H7563"\w* \w the|strong="H1870"\w* \w man|strong="H7563"\w*,
\q2 \w nor|strong="H3808"\w* \w stand|strong="H5975"\w*
\q1
\v 2 \w but|strong="H3588"\w* \w his|strong="H3068"\w* \w delight|strong="H2656"\w* \w is|strong="H3068"\w* \w in|strong="H3068"\w* \w Yahweh|strong="H3068"\w*’s\f + \fr 1:2 \ft note\f* \w law|strong="H8451"\w*.
\c 2
\q1
\v 1 \w Why|strong="H4100"\w*
'''


def norm(s: str) -> str:
    return " ".join(s.split())


def test_genesis_1_1_is_clean():
    assert norm(clean(GEN_1_1)) == "In the beginning, God created the heavens and the earth."


def test_wj_is_not_mistaken_for_w():
    raw = r'\wj \+w Hello|strong="G1"\+w* there\wj*'
    assert norm(clean(raw)) == "Hello there"


def test_parse_psalm_structure():
    book = parse_text(PSALM, BOOK_BY_CODE["PSA"])
    assert book.chapter_label == "Psalm"
    assert [c.number for c in book.chapters] == [1, 2]

    ch1 = book.chapters[0]
    assert [p.style for p in ch1.paragraphs] == ["q1", "q2", "q1"]
    first = ch1.paragraphs[0].segments[0]
    assert (first.verse, first.text) == ("1", "Blessed is the man,")
    assert ch1.paragraphs[1].segments[0].verse is None
    assert ch1.paragraphs[2].segments[0].text == "but his delight is in Yahweh’s law."
    assert book.chapters[1].paragraphs[0].segments[0].text == "Why"

def test_empty_verse_dropped_and_speaker_kept():
    raw = r'''
\c 8
\p
\v 36 Text here.
\v 37
\v 38 More text.
\sp Beloved
\q1
\v 1 A line.
'''
    book = parse_text(raw, BOOK_BY_CODE["SNG"])
    ch = book.chapters[0]
    verses = [s.verse for p in ch.paragraphs for s in p.segments if s.verse]
    assert verses == ["36", "38", "1"]
    assert [p.style for p in ch.paragraphs] == ["p", "sp", "q1"]