# AGENTS.md

This file provides guidance to coding agents when working with code in this repository.

`ichingpy` is a typed Python (>=3.12) library for I-Ching hexagrams, Four Pillars, and three divination methods: I-Ching readings (周易), Six Lines charts (六爻) and Plum Blossom charts (梅花易数).

## Commands

```bash
uv sync --locked --extra dev --python 3.12   # CI uses 3.12; the locked pydantic-core fails to build on 3.15

uv run pytest -n auto                        # full suite (about 3500 tests), in parallel
uv run pytest --no-cov tests/unit/test_calendar.py            # one file
uv run pytest --no-cov tests/unit/test_calendar.py -k <name>  # one test

uv run ruff check
uv run ruff format --check
uv run mypy                                  # strict, checks src/ only
uv run zensical build --strict               # the Chinese docs site (default), into site/
uv run zensical build --strict -f zensical.en.toml  # then the English site, into site/en/
```

Pass `--no-cov` for partial runs: pytest is configured with `--cov-fail-under 80`, so a subset otherwise exits with an error even when its tests pass. CI runs the lint, format, type and docs commands above from the lock file, and the full test suite serially, with `pip install -e .` and current (not locked) dependencies. It also checks that the built wheel and sdist include `data/iching_zh.json` and `py.typed`.

## Architecture

Layers in `src/ichingpy`, from the bottom:

- `enum/`: the domain concepts. Most are `MixEnum` members (`value`, Chinese `label`, `to_dict()` with `name`, `value` and `label`). Relations between concepts live here as methods (e.g. `EarthlyBranch.clashes`, `FivePhase.seasonal_strength`), as does the cyclic arithmetic of stems and branches.
- `calendar.py`: exact solar-term boundaries, on top of `lunar_lite`. Datetimes without a time zone are Beijing time. `lunar_lite` uses the Julian calendar before 15 October 1582 while `datetime` is always Gregorian, so convert through the helpers here.
- `model/`: `Line` → `Trigram` → `Hexagram`, plus `SexagenaryCycle` and `FourPillars`. `model/interpretation/` has the per-method interpretation of lines, trigrams and hexagrams.
- `divination/`: the engines, their rules, and their results.

### Engines, rules and charts

- `interpret()` returns a separate result (`IChingReading`, `SixLinesChart`, `PlumBlossomChart`) and does not change the hexagram. The older `execute()` (I-Ching and Six Lines engines only) sets `hexagram.interpretation` in place. The `Hexagram` classmethod constructors (`from_binary`, `from_three_coins`, `from_datetime`, `from_yarrow_stalks`, `random`) go through `from_lines()`, which calls `IChingDivinationEngine().execute()`, hence the local import there that avoids a cycle. Plain `Hexagram(inner=..., outer=...)` sets no interpretation.
- Conventions where schools differ are fields of the frozen pydantic models `SixLinesRules` and `PlumBlossomRules`, usually with a `MixEnum` of options. Add an option there rather than hard-coding one school in an engine.
- **Six Lines**: the engine (`six_lines.py`) computes everything, and `six_lines_chart.py` holds frozen dataclasses that store, export and render it. `interpret()` builds the chart in stages with `dataclasses.replace`. Many facts need the day pillar, the month pillar or both, and are `None` without them.
- **Plum Blossom**: the reverse. `PlumBlossomCaster` makes a `PlumBlossomCast`, the engine is thin, and `PlumBlossomChart` stores only its inputs (line statuses, rules, cast, month, omens, posture) and derives the rest in properties. It needs exactly one moving line.
- Charts report explainable facts from the books, not judgments of good or bad fortune.

### Conventions that are easy to get wrong

- Lines are ordered from the bottom up; only rendering reverses them. Line positions in charts are 1 to 6.
- `LineStatus` values are 0 changing yin, 1 static yang, 2 static yin, 3 changing yang, so `value % 2` is 1 for yang. `Hexagram.from_binary` takes these values, not just 0 and 1.
- `Hexagram.transformed` is a `cached_property` that shares the static lines of the original, and `SixLinesDivinationEngine.execute()` sets the interpretations of its trigrams; `get_transformed()` returns a fresh copy that shares no lines.
- The display language is global class state (default Chinese), set by `ichingpy.set_language()`; an `IChingDivinationEngine` created with its own `language` keeps it. Tests that change it must set it back to `"zh"`. `to_dict()` output must not depend on it.
- `load_iching_texts` is cached and shared, so never change its result.

## Sources and documentation

- Rules and their docstrings quote the classical books (《增删卜易》, 《梅花易数》 and others) with the chapter. Quotations are checked against specific online transcriptions, named in the `SixLinesRules` docstring (《增删卜易》), in `data/plum_blossom_images_zh.json`, returned by `TrigramImage.source()` (《梅花易数》), and in `data/iching_en.json` (Legge's English 周易); mark one that has not been checked with "not checked against a source text", as the existing ones do. Tests include the books' worked examples.
- A new public class or enum needs exporting from its subpackage's `__init__.py` and from `ichingpy/__init__.py` (import and `__all__`), a `:::` directive on its module's page in `docs/api/<subpackage>/` (one page per module, holding all its documented classes); a new module also needs a new page and a `nav` entry in `zensical.toml`. Copy every change under `docs/api/` to `docs/en/api/` and add the same `nav` entry to `zensical.en.toml` (page labels are class names in both; only section names are translated); `tests/unit/test_docs.py` checks both.
- `README_CN.md` is the Chinese counterpart of `README.md`; update both.
- The docs site is in Chinese at `/ichingpy/` (`zensical.toml`, pages in `docs/`) and in English at `/ichingpy/en/` (`zensical.en.toml`, pages in `docs/en/`), with the same page paths. A change to a page in one language needs the same change in the other, and code and output blocks stay identical in both. API pages come from the English docstrings in both.
- `docs/en/roadmap/v0.2-roadmap.md` is a historical record, not the current plan, and is in English only.

## Releases

release-please opens the release PR from the Conventional Commits on `main` (e.g. `feat(plum-blossom): ...`) and maintains `CHANGELOG.md` and the version, so do not edit those by hand. Tags have no `v` prefix; only the two oldest, `v0.0.0` and `v0.1.2`, have one. Publishing to PyPI and deploying the docs follow from the release.
