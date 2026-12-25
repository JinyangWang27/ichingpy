import json
from itertools import product

import pytest

from ichingpy import (
    EarthlyBranch,
    ImageCategory,
    PlumBlossomCaster,
    PlumBlossomDivinationEngine,
    PlumBlossomRules,
    ThreeNumberLine,
    Trigram,
    TrigramImage,
    TrigramRole,
)
from ichingpy.divination.plum_blossom_images import _load_trigram_images

NAMES = ["乾", "兑", "离", "震", "巽", "坎", "艮", "坤"]
THIRD = PlumBlossomRules(three_number_line=ThreeNumberLine.THIRD)
# Characters that the conversion to simplified characters must not leave.
TRADITIONAL = set("乾為兌離長馬雞龍頭髮體魚鳥書門東無與來時")


def test_every_trigram() -> None:
    for number, name in enumerate(NAMES, start=1):
        image = TrigramImage.of(Trigram.from_pre_trigram_number(number))
        assert image == TrigramImage.of(name)
        assert image.trigram == name
        assert image.cast_things and image.things
        present = [c for c, _ in image.categories]
        assert present == [c for c in ImageCategory if c in present]


def test_categories_the_book_lists() -> None:
    for name in NAMES:
        present = {c for c, _ in TrigramImage.of(name).categories}
        missing = set(ImageCategory) - present
        assert missing == {"坎": {ImageCategory.ANIMAL}, "艮": {ImageCategory.SURNAME}}.get(name, set())
    assert TrigramImage.of("坎").get(ImageCategory.ANIMAL) == ()
    assert TrigramImage.of("艮").get(ImageCategory.SURNAME) == ()


def test_items() -> None:
    for name in NAMES:
        image = TrigramImage.of(name)
        lists = [image.cast_things, image.things, *(items for _, items in image.categories)]
        for items in lists:
            assert items
            for item in items:
                assert item and item == item.strip()
                assert not set(item) & {"、", "。"} or "（" in item
                # Only 乾 the trigram may stay; the traditional 乾 of 乾燥 is converted.
                assert not (set(item) & TRADITIONAL) - {"乾"}
                assert "乾燥" not in item


def test_known_items() -> None:
    # The first and last items of each list, from 卷一 of the transcription.
    qian = TrigramImage.of("乾")
    assert (qian.cast_things[0], qian.cast_things[-1]) == ("天", "水寒")
    assert (qian.things[0], qian.things[-1]) == ("玄黄", "刚物")
    assert qian.get(ImageCategory.WEATHER) == ("天", "冰", "雹", "霰")
    assert qian.get(ImageCategory.PERSON) == ("君", "父", "大人", "老人", "长者", "官宦", "名人", "公门人")
    assert qian.get(ImageCategory.NUMBER) == ("一", "四", "九")
    assert "宜乾山气脉" in qian.get(ImageCategory.GRAVE)
    li = TrigramImage.of("离")
    assert li.cast_things[-1] == "干燥物"
    assert "干燥之物" in li.get(ImageCategory.OBJECT)
    kan = TrigramImage.of("坎")
    assert "卑湿之地（沟渎、池沼、凡有水处）" in kan.get(ImageCategory.PLACE)
    zhen = TrigramImage.of("震")
    assert "乐器（属竹木者）" in zhen.get(ImageCategory.OBJECT)
    assert "苇" in zhen.things
    xun = TrigramImage.of("巽")
    assert xun.things[xun.things.index("山木之禽鸟") + 1] == "香"
    gen = TrigramImage.of("艮")
    assert gen.cast_things[-3:] == ("爪", "鼻", "黄色")


def test_directions_of_the_later_heaven_chart() -> None:
    # 八卦方位图: "离南坎北，震东兑西". The cast from a direction takes the trigram of the direction.
    directions = {name: TrigramImage.of(name).get(ImageCategory.DIRECTION) for name in NAMES}
    assert directions == {
        "乾": ("西北",),
        "兑": ("西方",),
        "离": ("南",),
        "震": ("东",),
        "巽": ("东南",),
        "坎": ("北方",),
        "艮": ("东北方",),
        "坤": ("西南",),
    }


def test_unknown_name() -> None:
    with pytest.raises(ValueError, match="not the name of a trigram"):
        TrigramImage.of("干")


def test_image_is_frozen_and_hashable() -> None:
    image = TrigramImage.of("兑")
    with pytest.raises(ValueError):
        image.trigram = "乾"
    assert hash(image) == hash(TrigramImage.of("兑"))
    assert len({TrigramImage.of(name) for name in NAMES + NAMES}) == 8


def test_source() -> None:
    source = TrigramImage.source()
    assert source["book"] == "《梅花易数》卷一"
    assert set(source["sections"]) == {"cast_things", "things", "categories"}
    assert "Wikisource" in source["transcription"]
    assert "OpenCC" in source["conversion"]
    source["book"] = "changed"
    assert TrigramImage.source()["book"] == "《梅花易数》卷一"
    data = _load_trigram_images()
    assert list(data["trigrams"]) == NAMES
    labels = {c.label for c in ImageCategory}
    for images in data["trigrams"].values():
        assert set(images) == {"cast_things", "things", "categories"}
        assert set(images["categories"]) <= labels


def test_to_dict() -> None:
    image = TrigramImage.of("兑")
    result = image.to_dict()
    assert json.loads(json.dumps(result, ensure_ascii=False)) == result
    assert result["trigram"] == "兑"
    assert result["cast_things"] == list(image.cast_things)
    assert result["things"] == list(image.things)
    assert result["categories"][2] == {
        "category": {"name": "PERSON", "value": 3, "label": "人物"},
        "items": ["少女", "妾", "歌妓", "伶人", "译人", "巫师"],
    }
    assert len(result["categories"]) == len(ImageCategory)


def test_category_labels() -> None:
    assert [c.label for c in ImageCategory][:9] == [
        "天时",
        "地理",
        "人物",
        "人事",
        "身体",
        "时序",
        "动物",
        "静物",
        "屋舍",
    ]
    assert len(ImageCategory) == 27


def test_chart_images() -> None:
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    chart = PlumBlossomDivinationEngine().interpret(cast)
    images = chart.images
    assert list(images) == list(TrigramRole)
    assert [image.trigram for image in images.values()] == ["兑", "离", "乾", "巽", "艮"]
    assert images[TrigramRole.BODY] == TrigramImage.of(chart.body)

    assert "images" not in chart.to_dict()
    result = chart.to_dict(images=True)
    assert json.loads(json.dumps(result, ensure_ascii=False)) == result
    assert [item["role"]["label"] for item in result["images"]] == ["体卦", "用卦", "体互", "用互", "变卦"]
    assert result["images"][0] == {"role": TrigramRole.BODY.to_dict(), **TrigramImage.of("兑").to_dict()}
    assert {key: value for key, value in result.items() if key != "images"} == chart.to_dict()


@pytest.mark.parametrize(("upper", "lower", "moving"), list(product(range(1, 9), range(1, 9), range(1, 7))))
def test_every_chart(upper: int, lower: int, moving: int) -> None:
    chart = PlumBlossomDivinationEngine().interpret(PlumBlossomCaster(THIRD).from_numbers(upper, lower, moving))
    trigrams = [chart.body, chart.use, chart.body_nuclear, chart.use_nuclear, chart.transformed_use]
    assert [image.trigram for image in chart.images.values()] == [t.name for t in trigrams]
