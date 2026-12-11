import json
from dataclasses import dataclass, replace
from pathlib import Path

from .models import Chapter
from .refs import ReadingRef, parse_ref


@dataclass
class PlanDay:
    readings: list[ReadingRef]
    group: str | None = None          # e.g. "Month 1"; drives nested TOC


@dataclass
class PlanSpec:
    title: str
    label_style: str                  # "range" -> 'Exod 38 - Lev 3'; "list" -> 'Ps 1; Gen 1-2'
    days: list[PlanDay]
    credit: str | None = None         # shown on the title page

    def __post_init__(self) -> None:
        if self.label_style not in ("range", "list"):
            raise ValueError(f"label_style must be 'range' or 'list', got {self.label_style!r}")


def refs_from_chapters(chapters: list[Chapter]) -> list[ReadingRef]:
    """Collapse consecutive whole chapters into one ref per book."""
    refs: list[ReadingRef] = []
    for ch in chapters:
        if refs and refs[-1].book == ch.book_code and refs[-1].last_chapter == ch.number - 1:
            refs[-1] = replace(refs[-1], last_chapter=ch.number)
        else:
            refs.append(ReadingRef(ch.book_code, ch.number, ch.number))
    return refs


def save_spec(spec: PlanSpec, path: Path) -> None:
    """Valid JSON, written by hand so each day sits on one line (clean diffs)."""
    head = {"title": spec.title, "label_style": spec.label_style, "credit": spec.credit}
    lines = ["{"]
    for key, value in head.items():
        lines.append(f"  {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)},")
    lines.append('  "days": [')
    days = [
        json.dumps({"group": d.group, "readings": [str(r) for r in d.readings]}, ensure_ascii=False)
        for d in spec.days
    ]
    lines.append(",\n".join(f"    {d}" for d in days))
    lines += ["  ]", "}"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_spec(path: Path) -> PlanSpec:
    data = json.loads(path.read_text(encoding="utf-8"))
    days = [
        PlanDay([parse_ref(r) for r in d["readings"]], d.get("group"))
        for d in data["days"]
    ]
    return PlanSpec(data["title"], data["label_style"], days, data.get("credit"))