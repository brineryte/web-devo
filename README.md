# Bible Reading Plan Renderer
Generate Kindle-friendly, reflowable EPUBs of the [World English Bible](https://ebible.org/) (WEB) as devotional Bible reading plans.

The WEB is a public-domain modern-English translation. This project parses its USFM source files and packages the text into one-page-per-day EPUBs, with a table of contents built for navigating a year-long reading habit on an e-reader.

> Personal-use project. See [Licensing](#licensing) before sharing or publishing any generated EPUB.

## Reading plans

| Plan | Days | Description |
|------|------|-------------|
| **Read the Bible in 6 Months** | 180 | Whole chapters only, balanced so each day has a similar word count (about 4,200 words/day). |
| **Navigators Bible Reading Plan** | 300 | 12 months x 25 days, 4 readings per day (e.g. `Matt 1:1-17; Acts 1:1-11; Ps 1; Gen 1-2`), sliced at verse level. |

Each plan covers the 66-book Protestant canon. Every verse appears exactly once, which `check_plan.py` verifies.

### EPUB features

- One XHTML file per day, with chapter headings, superscript verse numbers, and poetry laid out with hanging indents.
- Generated cover image (1600x2560 JPEG, Georgia), colored per plan.
- **Six-month plan:** a dual table of contents, **Read by Day** (180 entries) and **Read by Book** (66 books, each with its chapters). There is also an in-book "Read by Book" page for readers with weak TOC UI.
- **Navigators plan:** table of contents nested by month, with the Navigators copyright on the title page.
- Footnotes, cross-references, Strong's markup, and section headings are stripped for a clean reading experience.

## How it works

```
USFM files -> parser -> PlanSpec (JSON of reading strings) -> resolve() -> Day objects -> render -> EPUB
```

- **Plans are data.** `plans/six-months.json` and `plans/navigators.json` are committed, hand-editable sources of truth: one day per line, each day a list of readings like `PSA 18:1-24`.
- **The optimizer is not part of the build.** `build_plan` (a dynamic-programming partitioner minimizing squared deviation from the target day size) was used once to generate the six-month plan, which was then frozen to JSON. Day boundaries can be hand-tuned afterward.
- **Fail loudly.** The parser raises on unknown markers or leftover markup, and verse slicing raises if a verse would straddle a slice boundary.

## Setup

Requires Python 3.10+.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

An editable install is required: `config.py` locates the project root relative to the package source.

Georgia must be installed (it ships with Windows) for cover generation. The build raises if the font is missing.

### Source text

Download the WEB **USFM** files (classic edition) from [ebible.org](https://ebible.org/) and place them in `data/`, named like `02-GENeng-web.usfm`. The deuterocanonical books may be present; they are ignored.

For the Navigators plan, `data/navigators-plan.txt` is also needed. It is not redistributed here.

## Usage

Run entry points from `scripts/` (running a package file directly breaks its relative imports).

```powershell
# Build an EPUB into out/
python scripts/build_epub.py plans/six-months.json
python scripts/build_epub.py plans/navigators.json

# Verify a plan: missing, duplicated, and extra verses, plus word totals
python scripts/check_plan.py plans/six-months.json
```

Other scripts:

| Script | Purpose |
|--------|---------|
| `check_parse.py` | Sanity-check parse totals (66 books, 1,189 chapters, ~750k words) |
| `marker_survey.py` | Survey USFM markers in the source files |
| `plan_report.py` | Per-day load report for the optimizer |
| `freeze_plan.py` | Run the optimizer and write `plans/six-months.json`. Refuses to overwrite an existing plan without `--force`. |
| `import_navigators.py` | Convert the Navigators text into `plans/navigators.json` (`--encoding mac_roman` if the source is mojibake) |

> **Warning:** do not re-run `freeze_plan.py --force`. It would overwrite the hand-tuned six-month plan.

## Tests

```powershell
pytest
```

## Project layout

```
data/           WEB USFM files + Navigators text (not committed)
plans/          Frozen plan specs (JSON), committed
out/            Built EPUBs
scripts/        Command-line entry points
src/webdevo/    Package: parser, planner, plan specs, renderer, EPUB builder, cover
tests/          pytest suite
```

## Licensing

- The **World English Bible** text is public domain. Check [ebible.org's guidance](https://ebible.org/) on use of the "World English Bible" name for a derivative with footnotes and headings removed before any public release.
- The **Navigators Bible Reading Plan** is (c) 2005 The Navigators, adapted from the *Discipleship Journal Bible Reading Plan*. It may be reprinted free of charge for non-commercial use only, so the Navigators EPUB **must not be sold**. Its copyright notice is kept on the title page.

## Status

Both plans build and pass verification. Not yet done: `epubcheck` validation, a Kindle Previewer pass, and a decision on the author/metadata fields.
