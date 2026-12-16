# %%
from typing import Any, Self

from ichingpy.enum import EarthlyBranch, HeavenlyStem
from ichingpy.enum.language import Language


class SexagenaryCycle:
    """The SexagenaryCycle (干支) class."""

    display_language = Language.CHINESE

    def __init__(self, stem: HeavenlyStem, branch: EarthlyBranch):
        """Initialize a new instance of the SexagenaryCycle class.

        Args:
            stem (HeavenlyStem): The HeavenlyStem to use in the SexagenaryCycle.
            branch (EarthlyBranch): The EarthlyBranch to use in the SexagenaryCycle.
        """
        if int(stem) % 2 != int(branch) % 2:
            raise ValueError("Invalid combination of HeavenlyStem and EarthlyBranch.")

        self._stem = stem
        self._branch = branch

    @property
    def stem(self) -> HeavenlyStem:
        """HeavenlyStem: The stem. It is read-only, so that the hash does not change."""
        return self._stem

    @property
    def branch(self) -> EarthlyBranch:
        """EarthlyBranch: The branch. It is read-only, so that the hash does not change."""
        return self._branch

    @property
    def value(self) -> int:
        """int: The position in the cycle, from 1 (甲子) to 60 (癸亥)."""
        return (6 * int(self.stem) - 5 * int(self.branch) - 1) % 60 + 1

    @classmethod
    def from_int(cls, value: int) -> Self:
        """Create a new instance of the SexagenaryCycle from an integer.

        Args:
            value (int): The integer value
        """
        stem = HeavenlyStem((value - 1) % 10 + 1)
        branch = EarthlyBranch((value - 1) % 12 + 1)
        return cls(stem, branch)

    def __repr__(self) -> str:
        """Return a string representation of the SexagenaryCycle.

        Returns:
            str: A string representation of the SexagenaryCycle.
        """
        if self.display_language is Language.ENGLISH:
            return f"{self.stem.name}({self.stem.value}) {self.branch.name}({self.branch.value})"
        return f"{self.stem.label}{self.branch.label}"

    def to_dict(self) -> dict[str, Any]:
        """Return the cycle with its stem and branch, ready for JSON.

        Returns:
            dict[str, Any]: The same for every display language.
        """
        return {
            "name": f"{self.stem.name}{self.branch.name}",
            "value": self.value,
            "label": f"{self.stem.label}{self.branch.label}",
            "stem": self.stem.to_dict(),
            "branch": self.branch.to_dict(),
        }

    def __int__(self) -> int:
        """Convert the SexagenaryCycle to an integer.

        Returns:
            int: The integer value of the SexagenaryCycle.
        """
        return self.value

    def __add__(self, other: Self | int) -> "SexagenaryCycle":
        """Add an integer or a SexagenaryCycle to the SexagenaryCycle.

        Args:
            other (int): The integer to add to the SexagenaryCycle.

        Returns:
            SexagenaryCycle: The resulting SexagenaryCycle after addition.
        """
        if isinstance(other, int):
            return SexagenaryCycle(self.stem + other, self.branch + other)
        return SexagenaryCycle(
            self.stem + int(other.stem), self.branch + int(other.branch)
        )

    def __radd__(self, other: Self | int) -> "SexagenaryCycle":
        return self.__add__(other)

    def __eq__(self, other: Any) -> bool:
        """Return True if the SexagenaryCycle is equal to the other SexagenaryCycle.

        Args:
            other (SexagenaryCycle): The other SexagenaryCycle to compare.

        Returns:
            bool: True if the SexagenaryCycle is equal to the other SexagenaryCycle.
        """
        if not isinstance(other, SexagenaryCycle):
            return NotImplemented
        return self.value == other.value

    def __hash__(self) -> int:
        return hash(self.value)

    def __sub__(self, other: Self | int) -> "SexagenaryCycle":
        """Subtract an integer or a SexagenaryCycle from the SexagenaryCycle.

        Args:
            other (int): The integer to subtract from the SexagenaryCycle.

        Returns:
            SexagenaryCycle: The resulting SexagenaryCycle after subtraction.
        """
        if isinstance(other, int):
            return SexagenaryCycle(self.stem - other, self.branch - other)
        return SexagenaryCycle(
            self.stem - int(other.stem), self.branch - int(other.branch)
        )

    def __rsub__(self, other: Self | int) -> "SexagenaryCycle":
        return self.__sub__(other)

    def kong_wang(self) -> tuple[EarthlyBranch, EarthlyBranch]:
        """Return the two void branches (空亡) for the 旬 containing this cycle.

        In each decade (旬) of the 60-cycle, 10 Heavenly Stems pair with 10 of the 12
        Earthly Branches, leaving 2 branches unpaired — these are 空亡 (void).

        Algorithm: subtract (stem_offset) from branch to find the 旬首 branch,
        then the two void branches are at offsets +10 and +11 from the 旬首 branch.

        Returns:
            tuple[EarthlyBranch, EarthlyBranch]: The two void (空亡) branches, in order.
        """
        xun_shou_branch = self.branch - (int(self.stem) - 1)
        return (xun_shou_branch + 10, xun_shou_branch + 11)

    @classmethod
    def set_language(cls, language: str) -> None:
        """Set the display language of the SexagenaryCycle.

        Args:
            language (Language): The display language to set.
        """
        cls.display_language = Language(language)


# %%
