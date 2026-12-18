from ichingpy.enum.mixed_enum import MixEnum


class Combination(MixEnum):
    """What a combination (合) does to a line, by whether it is static or changing.

    《增删卜易》六合章: "爻之合者，静而逢合，谓之合起；动而逢合，谓之合绊；爻与爻合，谓之合好；爻动化合，谓之化扶。"
    """

    RAISED = 1, "合起"
    """A static line that is combined: the combination raises it."""
    BOUND = 2, "合绊"
    """A changing line that is combined: the combination binds it."""
