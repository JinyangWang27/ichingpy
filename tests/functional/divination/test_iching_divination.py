import json
from importlib.resources import files

import pytest

import ichingpy as icp
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.interpretation.hexagram.iching_hexagram import IChingHexagramInterp


def interpret(lines: list[int]) -> IChingHexagramInterp:
    interpretation = Hexagram.from_binary(lines).interpretation
    assert isinstance(interpretation, IChingHexagramInterp)
    return interpretation


# 0: changing yin, 1: static yang, 2: static yin, 3: changing yang. The first line is at the bottom.
@pytest.mark.parametrize(
    "lines, judgement",
    [
        # 无动爻：本卦卦辞
        ([1, 1, 1, 1, 1, 1], "元亨，利贞。"),
        # 一爻动：本卦动爻爻辞 (乾 九二)
        ([1, 3, 1, 1, 1, 1], "见龙在田，利见大人。"),
        # 二爻动：本卦二动爻爻辞，以上爻为主，放在最后 (乾 初九、九二)
        ([3, 3, 1, 1, 1, 1], "潜龙勿用。\n见龙在田，利见大人。"),
        # 三爻动：本卦及之卦卦辞 (乾 -> 否)
        ([3, 3, 3, 1, 1, 1], "元亨，利贞。\n否之匪人，不利君子贞，大往小来。"),
        # 四爻动：之卦二不变爻爻辞，以下爻为主，放在最后 (乾 -> 观 九五、上九)
        ([3, 3, 3, 3, 1, 1], "观其生，君子无咎。\n观我生，君子无咎。"),
        # 五爻动：之卦不变爻爻辞 (乾 -> 剥 上九)
        ([3, 3, 3, 3, 3, 1], "硕果不食，君子得舆，小人剥庐。"),
        # 六爻动：乾坤用“用爻”
        ([3, 3, 3, 3, 3, 3], "见群龙无首，吉。"),
        ([0, 0, 0, 0, 0, 0], "利永贞。"),
        # 六爻动：其他卦用之卦卦辞 (否 -> 泰)
        ([0, 0, 0, 3, 3, 3], "小往大来，吉亨。"),
    ],
)
def test_judgement_uses_the_lines_named_by_the_rules(lines: list[int], judgement: str):
    assert interpret(lines).get_judgement() == judgement


def test_interpretation_of_transformed_hexagram_can_be_shown():
    transformed = interpret([3, 1, 1, 1, 1, 1]).transformed
    assert repr(transformed).startswith("姤\n")
    assert transformed.get_judgement() == transformed.text


def test_hexagram_can_be_created_with_english_display():
    icp.set_language("en")
    try:
        assert interpret([1, 1, 1, 1, 1, 1]).name == "Qián"
    finally:
        icp.set_language("zh")


def test_line_names_match_the_lines():
    hexagrams = json.loads(files("ichingpy").joinpath("data", "iching_zh.json").read_text(encoding="utf8"))["hexagrams"]
    assert len(hexagrams) == 64
    for key, hexagram in hexagrams.items():
        values = [int(value) for value in key.strip("()").split(",")]
        digits = ["九" if value else "六" for value in values]
        expected = [f"初{digits[0]}", *(d + p for d, p in zip(digits[1:5], "二三四五")), f"上{digits[5]}"]
        assert [line["name"] for line in hexagram["lines"].values()] == expected, hexagram["name"]
