import json
import re
from importlib.resources import files
from typing import Any

import pytest

import ichingpy as icp
from ichingpy.divination.iching import load_iching_texts
from ichingpy.enum.language import Language


def load(language: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(
        files("ichingpy").joinpath("data", f"iching_{language}.json").read_text(encoding="utf8")
    )
    return data


ZH = load("zh")["hexagrams"]
EN_FILE = load("en")
EN = EN_FILE["hexagrams"]


def read_en(lines: list[int]) -> icp.IChingReading:
    return icp.IChingDivinationEngine(language="en").interpret(icp.Hexagram.from_binary(lines))


def test_english_texts_have_the_structure_of_the_chinese_texts() -> None:
    assert list(EN) == list(ZH)
    for key, zh in ZH.items():
        en = EN[key]
        assert en.keys() == zh.keys(), zh["name"]
        assert list(en["lines"]) == list(zh["lines"]) == ["1", "2", "3", "4", "5", "6"]
        for line in [*en["lines"].values(), *([en["use"]] if "use" in en else [])]:
            assert line.keys() == {"name", "text", "image"}


def test_english_texts_have_every_hexagram_and_line() -> None:
    lines = [line for hexagram in EN.values() for line in hexagram["lines"].values()]
    uses = [hexagram["use"] for hexagram in EN.values() if "use" in hexagram]
    assert (len(EN), len(lines), len(uses)) == (64, 384, 2)
    assert [hexagram["name"] for hexagram in EN.values() if "use" in hexagram] == ["Qián", "Kūn"]
    fields = ("name", "text", "image", "tuan")
    texts = [hexagram[field] for hexagram in EN.values() for field in fields if field in hexagram]
    texts += [line[field] for line in [*lines, *uses] for field in ("name", "text", "image")]
    for text in texts:
        assert text == text.strip() and text
        assert not any(mark in text for mark in ("<", ">", "&", "[paragraph")), text
        assert not re.search(r"\bp\. \d", text), text  # page numbers of the printed book


def test_english_names_are_unique_except_lu() -> None:
    names = [hexagram["name"] for hexagram in EN.values()]
    assert [name for name in set(names) if names.count(name) > 1] == ["Lǚ"]  # 履 and 旅


def test_english_line_names_match_the_lines() -> None:
    places = ["First {}", "{} Two", "{} Three", "{} Four", "{} Five", "Top {}"]
    for key, hexagram in EN.items():
        values = [int(value) for value in key.strip("()").split(",")]
        expected = [place.format("Nine" if value else "Six") for place, value in zip(places, values)]
        assert [line["name"] for line in hexagram["lines"].values()] == expected, hexagram["name"]
    assert (EN["(1, 1, 1, 1, 1, 1)"]["use"]["name"], EN["(0, 0, 0, 0, 0, 0)"]["use"]["name"]) == (
        "Use of Nine",
        "Use of Six",
    )


def test_english_texts_name_their_source() -> None:
    source = EN_FILE["source"]
    assert "James Legge" in source["translation"] and "1882" in source["translation"]
    assert "Appendix II" in source["image"] and "Appendix I," in source["tuan"]


def test_english_tuan_is_given_where_the_chinese_texts_have_it() -> None:
    assert [key for key in EN if "tuan" in EN[key]] == [key for key in ZH if "tuan" in ZH[key]]
    # Legge, Appendix I, LXIV (未济 彖传)
    assert EN["(0, 1, 0, 1, 0, 1)"]["tuan"].startswith("'Wei Žî intimates progress and success")


@pytest.mark.parametrize(
    "key, line, text, image",
    [
        # Legge, Text I.1 and Appendix II, I.1 (乾 初九)
        ("(1, 1, 1, 1, 1, 1)", "1", "the dragon lying hid (in the deep)", "'The dragon lies hid in the deep;"),
        # Text LXIV.6 and Appendix II, LXIV.6 (未济 上九)
        ("(0, 1, 0, 1, 0, 1)", "6", "gets his head immersed", "'He drinks and gets his head immersed:'"),
    ],
)
def test_english_lines_are_in_place(key: str, line: str, text: str, image: str) -> None:
    assert text in EN[key]["lines"][line]["text"]
    assert EN[key]["lines"][line]["image"].startswith(image)


def test_english_hexagram_texts_are_in_place() -> None:
    assert EN["(1, 1, 1, 1, 1, 1)"]["image"].startswith("Heaven, in its motion, (gives the idea of) strength.")
    assert EN["(0, 0, 0, 0, 0, 0)"]["use"]["text"].endswith("advantage will arise.")
    assert EN["(1, 0, 0, 0, 1, 0)"]["text"].startswith("Kun (indicates that in the case which it presupposes)")


@pytest.mark.parametrize(
    "lines, sources",
    [
        ([1, 1, 1, 1, 1, 1], [("Qián", None, True)]),
        ([1, 3, 1, 1, 1, 1], [("Qián", "Nine Two", True)]),
        ([3, 3, 1, 1, 1, 1], [("Qián", "First Nine", False), ("Qián", "Nine Two", True)]),
        ([3, 3, 3, 1, 1, 1], [("Qián", None, True), ("Pǐ", None, True)]),
        ([3, 3, 3, 3, 1, 1], [("Guān", "Top Nine", False), ("Guān", "Nine Five", True)]),
        ([3, 3, 3, 3, 3, 1], [("Bō", "Top Nine", True)]),
        ([3, 3, 3, 3, 3, 3], [("Qián", "Use of Nine", True)]),
        ([0, 0, 0, 0, 0, 0], [("Kūn", "Use of Six", True)]),
        ([0, 0, 0, 3, 3, 3], [("Tài", None, True)]),
    ],
)
def test_english_judgement_follows_the_same_rules(
    lines: list[int], sources: list[tuple[str, str | None, bool]]
) -> None:
    assert [(text.hexagram, text.line, text.is_main) for text in read_en(lines).judgement] == sources


def test_english_reading() -> None:
    reading = read_en([3, 1, 1, 1, 1, 1])
    assert (reading.name, reading.lines[0].name) == ("Qián", "First Nine")
    assert reading.lines[0].text == EN["(1, 1, 1, 1, 1, 1)"]["lines"]["1"]["text"]
    assert reading.transformed is not None and reading.transformed.name == "Gòu"
    assert reading.render().startswith("Qián -> Gòu\nKhien (represents) what is great")


def test_set_language_switches_engines_without_a_language() -> None:
    hexagram = icp.Hexagram.from_binary([1, 1, 1, 1, 1, 1])
    icp.set_language("en")
    try:
        assert icp.IChingDivinationEngine().get_language() is Language.ENGLISH
        assert icp.IChingDivinationEngine().interpret(hexagram).name == "Qián"
        assert icp.IChingDivinationEngine(language="zh").interpret(hexagram).name == "乾"
    finally:
        icp.set_language("zh")
    assert icp.IChingDivinationEngine().interpret(hexagram).name == "乾"
    assert icp.IChingDivinationEngine(language="en").interpret(hexagram).name == "Qián"


def test_reading_does_not_change_the_shared_texts() -> None:
    read_en([3, 0, 1, 2, 1, 1])
    assert load_iching_texts(Language.ENGLISH) == EN
    assert load_iching_texts(Language.CHINESE) == ZH


def test_unknown_language_is_refused() -> None:
    with pytest.raises(ValueError):
        icp.IChingDivinationEngine(language="fr")
