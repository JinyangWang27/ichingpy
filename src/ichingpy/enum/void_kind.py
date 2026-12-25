from ichingpy.enum.mixed_enum import MixEnum


class VoidKind(MixEnum):
    """Whether a void line (旬空) really counts as void.

    《增删卜易》旬空章: "旺不为空，动不为空，动而化空，伏而旺相，皆不为空，有日建动爻生扶者，亦不为空。
    月破为空，有气不动亦为空，伏而被克亦为空，真空为空。"

    真空 is used here in the wide sense, "really void". 增删卜易 also uses 真空 in a narrow sense, for a void line whose
    phase is dead in the month ("春土夏金秋是木，三冬逢火是真空"). That is one of the cases of the wide sense.
    """

    TRUE_VOID = 1, "真空"
    """The line is void: it has no effect until the void ends (出空)."""
    FALSE_VOID = 2, "假空"
    """The line is void in name only: it is strong, moving, supported, or filled by the day clash."""
