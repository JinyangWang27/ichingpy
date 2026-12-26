"""The Chinese docs site (zensical.toml, docs/) and the English one
(zensical.en.toml, docs/en/) keep the same pages and share the API pages and
styles, which docs/en/ holds as copies."""

import tomllib
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
EN = DOCS / "en"
SHARED = ["api", "stylesheets"]
EN_ONLY = ["roadmap"]


def files(folder: Path, skip: list[str]) -> set[str]:
    return {
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.is_file() and path.relative_to(folder).parts[0] not in skip
    }


def nav_pages(config: str) -> list[str]:
    def walk(items: list[Any]) -> list[str]:
        pages = []
        for item in items:
            for value in item.values():
                pages.extend(walk(value) if isinstance(value, list) else [value])
        return pages

    with (ROOT / config).open("rb") as f:
        return walk(tomllib.load(f)["project"]["nav"])


@pytest.mark.parametrize("folder", SHARED)
def test_english_copies_match(folder: str):
    zh, en = DOCS / folder, EN / folder
    assert files(zh, []) == files(en, [])
    for name in files(zh, []):
        assert (zh / name).read_bytes() == (en / name).read_bytes(), name


def test_both_languages_have_the_same_pages():
    assert files(DOCS, ["en", *SHARED]) == files(EN, [*SHARED, *EN_ONLY])


def test_both_navs_list_the_same_pages():
    zh, en = nav_pages("zensical.toml"), nav_pages("zensical.en.toml")
    assert zh == en
    assert {page for page in zh if page.startswith("api/")} == {f"api/{name}" for name in files(DOCS / "api", [])}
