import importlib.resources
import json
from functools import cache
from typing import Any, Self

from pydantic import BaseModel, ConfigDict

from ichingpy.enum.image_category import ImageCategory
from ichingpy.model.trigram import Trigram


@cache
def _load_trigram_images() -> dict[str, Any]:
    """Return `data/plum_blossom_images_zh.json`: its `source` and the images of each trigram by name.

    The result is shared between calls, so it must not be changed.
    """
    path = importlib.resources.files("ichingpy").joinpath("data", "plum_blossom_images_zh.json")
    with path.open(encoding="utf8") as f:
        data: dict[str, Any] = json.load(f)
    return data


class TrigramImage(BaseModel):
    """The images of a trigram (八卦类象) in 《梅花易数》卷一, as the book lists them.

    The book has three lists. `cast_things` is 八卦万物属类 in 物卦起例, the things that give the upper trigram of a
    cast from what is seen ("以物为上卦"), as 老人 gives 乾 in 老人有忧色占. `things` is 八卦类象. `categories` is the
    later 八卦万物属类, by category (天时, 人物, 身体, 动物 and so on). The items of each list are in the book's order;
    the categories are in the order of `ImageCategory`, which is the book's order for 乾.

    The text is from an online transcription of Wikisource, converted to simplified characters; `source()` names it
    and the corrections. It is Chinese only, whatever the display language. These are data: the library does not
    choose an image for a chart or read one (断语).
    """

    model_config = ConfigDict(frozen=True)

    trigram: str
    """The name of the trigram, such as 兑."""
    cast_things: tuple[str, ...]
    """八卦万物属类 in 物卦起例 (并为上卦), such as 兑 少女, 舌, 羊."""
    things: tuple[str, ...]
    """八卦类象, such as 兑 金刃, 金器, 乐器."""
    categories: tuple[tuple[ImageCategory, tuple[str, ...]], ...]
    """八卦万物属类: each category with its items, in the order of `ImageCategory`. A category the book does not list
    for the trigram is left out: 坎 has no 动物, and 艮 has no 姓字. `get()` looks a category up."""

    @classmethod
    def of(cls, trigram: Trigram | str) -> Self:
        """Return the images of a trigram.

        Args:
            trigram (Trigram | str): A trigram, or its name such as "兑".

        Raises:
            ValueError: If the name is not that of a trigram.
        """
        name = trigram.name if isinstance(trigram, Trigram) else trigram
        images = _load_trigram_images()["trigrams"].get(name)
        if images is None:
            raise ValueError(f"{name!r} is not the name of a trigram")
        categories = tuple(
            (category, tuple(images["categories"][category.label]))
            for category in ImageCategory
            if category.label in images["categories"]
        )
        return cls(
            trigram=name,
            cast_things=tuple(images["cast_things"]),
            things=tuple(images["things"]),
            categories=categories,
        )

    @staticmethod
    def source() -> dict[str, Any]:
        """Return where the text is from: the book and its sections, the transcription, the conversion to simplified
        characters and the notes on the text. The result is a new copy."""
        source: dict[str, Any] = json.loads(json.dumps(_load_trigram_images()["source"]))
        return source

    def get(self, category: ImageCategory) -> tuple[str, ...]:
        """Return the items of a category, or an empty tuple when the book lists none for the trigram."""
        return next((items for c, items in self.categories if c is category), ())

    def to_dict(self) -> dict[str, Any]:
        """Return the images, ready for JSON. "categories" is a list of each category with its items."""
        return {
            "trigram": self.trigram,
            "cast_things": list(self.cast_things),
            "things": list(self.things),
            "categories": [
                {"category": category.to_dict(), "items": list(items)} for category, items in self.categories
            ],
        }
