from webdevo.models import Chapter, Paragraph, Segment
from webdevo.plan import Day
from webdevo.render import render_day


def test_render_day_basics():
    ch = Chapter("PSA", 1, [
        Paragraph("q1", [Segment("Blessed & happy", "1")]),
        Paragraph("q2", [Segment("line two")]),
    ])
    html = render_day(Day(1, [ch]), {"PSA": "Psalm"})
    assert "<h1>Day 1: Ps 1</h1>" in html
    assert "<h2>PSALM 1</h2>" in html
    assert '<p class="q1"><sup class="v">1</sup>Blessed &amp; happy</p>' in html
    assert '<p class="q2">line two</p>' in html


def test_day_labels():
    def day(*refs):
        return Day(1, [Chapter(code, n) for code, n in refs])

    assert day(("GEN", 1), ("GEN", 6)).label == "Gen 1-6"
    assert day(("GEN", 50)).label == "Gen 50"
    assert day(("EXO", 38), ("LEV", 3)).label == "Exod 38 - Lev 3"