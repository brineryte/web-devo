# web-devo: agent handoff

Project root is the folder containing `pyproject.toml` (the parent of `agent/`, if this file lives there).

## Goal
Python app that generates Kindle-friendly, reflowable EPUBs of the World English Bible (WEB)
as devotional reading plans. One codebase, two plans:
1. **Six months**: 180 days, whole chapters only, balanced by reading load.
2. **Navigators**: fixed 300-day plan (12 months x 25 days, 4 readings/day, verse-level slices).
Personal use for now. Publishing is possible later, which is why licensing notes below matter.

## Working agreements
- The user is an experienced developer (.NET, Python, Java). Be concise. Explain non-obvious decisions.
- Writing code is fine. Run `pytest` after every change.
- Plan before coding on anything touching more than one module. Don't refactor beyond the task.
- Fail loudly (raise) instead of silently dropping data.
- **Never change six-month output unintentionally.** Before and after any render/build change,
  build the EPUB, unzip both, and diff `day001.xhtml` plus a few others.
- **Never re-run the optimizer over `plans/six-months.json`.** It is hand-editable and may be
  hand-tuned. `freeze_plan.py` refuses to overwrite without `--force`; do not pass `--force`.
- Environment: Windows + PowerShell, Python 3.10+, venv at `.venv`, package installed with
  `pip install -e .` (`config.py` derives `ROOT` via `parents[2]`, so it must be an editable install).
- Run entry points via `scripts/` (or `python -m webdevo.<mod>`). Running a package file directly
  breaks its relative imports.

## Layout
- `data/` (gitignored): WEB USFM files (classic edition; includes deuterocanon, which we ignore),
  named like `02-GENeng-web.usfm`, plus `navigators-plan.txt`.
- `plans/` (committed, it is source): `six-months.json`, `navigators.json`.
- `out/` (gitignored): built EPUBs.
- `src/webdevo/`:
  - `config.py`: TITLE, DAYS, ROOT, DATA_DIR, PLANS_DIR, OUTPUT_DIR, AUTHOR (placeholder)
  - `books.py`: 66-book canonical table (`BOOKS`, `BOOK_BY_CODE`), `SINGLE_CHAPTER`
  - `models.py`: ChapterRef, Segment, Paragraph, Chapter (`word_count`, `char_count`, `span`), Book
  - `parser.py`: USFM -> Book models
  - `planner.py`: `partition_greedy`, `partition_optimal` (pure functions over a list of weights)
  - `refs.py`: `ReadingRef`, `parse_ref` (format `CODE ch[-ch][:v-v]`, e.g. `PSA 18:1-24`)
  - `planspec.py`: `PlanSpec`, `PlanDay`, `load_spec`, `save_spec`, `refs_from_chapters`
  - `excerpt.py`: `slice_chapter` (verse-level slicing), `verse_bounds`
  - `plan.py`: `Day`, `build_plan` (optimizer), `freeze`, `resolve` (PlanSpec -> Days), `range_label`
  - `navigators.py`: parses the Navigators text into a PlanSpec
  - `render.py`: Day -> XHTML body fragment, plus `CSS`
  - `build.py`: EbookLib packaging, `build(spec)`
- `scripts/`: `marker_survey`, `check_parse`, `plan_report`, `freeze_plan`, `import_navigators`,
  `build_epub <plan.json>`, `check_plan <plan.json>`
- `tests/`: pytest. `pyproject.toml` sets `pythonpath=["src"]`; dependency is `EbookLib`.

## Pipeline
USFM -> parser (Book/Chapter/Paragraph/Segment) -> PlanSpec (JSON of reading strings)
-> `resolve()` -> `Day` objects with text -> `render_day` -> EbookLib EPUB.
The optimizer (`build_plan`) is kept but is **not** part of the build. It only feeds `freeze_plan.py`.

## Key decisions
- 66-book whitelist in `books.py` drives order and filtering. No numeric filename ranges.
- Data model: verses are a marker in a stream. Chapter -> Paragraph(style) -> Segment(text, verse|None).
  `Segment.verse` is a `str` (may be "1-2" or "3a").
- Dropped on parse: footnotes, cross-refs, Strong's markup, section headings (`\s`, `\ms`), `\b`
  stanza breaks, empty verses (e.g. Acts 8:37, Luke 17:36). Kept: poetry levels, Psalm
  superscriptions (`\d`), Song of Solomon speaker labels (`\sp`).
- Parser raises on unknown markers and leftover markup. `PARAGRAPH_STYLES` and `IGNORED` must not
  overlap (asserted at import). `STANDALONE` styles (sp, d) never contain verses.
- Parse totals: 66 books, 1,189 chapters, ~750k words, ~4,167 words/day.
- Planner: DP minimizing squared deviation from target. Weight = `char_count`
  (chars/optimal had the best worst case; words and chars track each other closely).
- Six-month plan is frozen in `plans/six-months.json` and is the source of truth.
  Day boundaries may be hand-tuned. Run `check_plan.py` after any edit.
- Plan JSON: one day per line (clean diffs). `label_style` is `"range"` ("Exod 38 - Lev 3")
  or `"list"` ("Ps 1; Gen 1-2"). `group` (e.g. "Month 1") drives a nested TOC.
- Navigators specifics:
  - One-chapter books (OBA, PHM, 2JN, 3JN, JUD): "N to M" means **verses**, not chapters.
  - "Song of Songs" maps to SNG.
  - The source text may be Mac Roman mojibake. Use `import_navigators.py --encoding mac_roman` if needed.
  - Title page must keep the Navigators copyright (free non-commercial reprint only, so this EPUB
    must not be sold).
  - TOC is nested by month. Day heading is "Month 1, Day 1: Matt 1:1-17; Acts 1:1-11; Ps 1; Gen 1-2".
- Slicing rule: unnumbered text belongs to the previous verse; labels (sp/d) and text before verse 1
  belong to the next verse. A verse straddling a slice boundary raises.
- Known cosmetic quirk: a partial-chapter reading that starts mid-paragraph still gets a
  first-line indent. Harmless; fix later if wanted.
- EPUB: one XHTML per day (`dayNNN.xhtml`), `h1` = day title, `h2` = chapter heading uppercased in
  Python ("GENESIS 1", "PSALM 1" via `Book.chapter_label`; partial chapters append `:span`),
  verses as `<sup class="v">`, poetry via hanging-indent CSS classes. XML-escape all text.
  Stable identifier via uuid5 of the title.
- Plan text is public domain (WEB). Check ebible.org's wording on using the "World English Bible"
  name for a text with footnotes/headings stripped before any public release.

## Current status
- [x] Refs/planspec/excerpt/plan/build refactor applied; builds work for both plans
- [x] Six-month EPUB looks good in the reader
- [ ] Confirm `pytest` is green and `check_plan.py plans/six-months.json` reports 0 missing /
      0 duplicated / words OK
- [ ] Confirm `check_plan.py plans/navigators.json` is clean (versification mismatches?)
- [ ] `epubcheck` not yet run on either EPUB
- [ ] Kindle Previewer / real device not yet checked (poetry hanging indents are the likeliest difference)
- [ ] User still reviewing the six-month day boundaries for tweaks

## Next task: dual TOC for the six-month plan (design agreed, not yet built)
Two top-level TOC sections:
- **"Read by Day"**: flat, 180 entries.
- **"Read by Book"**: 66 books, each with its chapters (~1,189 links).
Implementation notes:
- Add `id="GEN-1"`-style anchors on the chapter `<h2>` in `render_day`. By Book links point to
  `dayNNN.xhtml#GEN-1`.
- EbookLib: every `epub.Link` needs a **unique `uid`** (otherwise the NCX is malformed). Nested
  `epub.Section` needs care. The current `_toc()` in `build.py` is all-or-nothing by `group`;
  the dual TOC is a new mode for `label_style == "range"`, not a change to Navigators.
- Enable only for `label_style == "range"`. Navigators partial chapters can split a chapter across
  two days, which makes chapter anchors ambiguous.
- Run `epubcheck` afterward, and diff the day XHTML to confirm the only change is the added ids.
- **Open questions, ask the user before building:**
  1. Also add an in-book "By Book" page in the spine (works on readers with weak TOC UI)?
  2. Should "Read by Day" also list chapters under each day (+1,189 entries), or stay flat?

## Backlog
- Cover image (Pillow-generated, about 1600x2560 JPEG; EbookLib `set_cover`)
- Daily content (synopsis / reflection / prayer): key by reading string (e.g. "GEN 1-7") so a moved
  boundary fails loudly. Synopsis at top of day, reflection/prayer at bottom.
- Navigators intro page (their guidance text, with copyright)
- Decide on `\b` stanza spacing in Psalms; set real `AUTHOR`/metadata
- Optional: per-plan CSS/render options on `PlanSpec` if Navigators should look different