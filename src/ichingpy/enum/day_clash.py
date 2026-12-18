from ichingpy.enum.mixed_enum import MixEnum


class DayClash(MixEnum):
    """What happens to a static line whose branch the day branch clashes (日冲静爻)."""

    HIDDEN_MOVEMENT = 1, "暗动"  # the line is strong, so the clash moves it
    DAY_BREAK = 2, "日破"  # the line is weak, so the clash breaks it
