import pytest

from ichingpy import EarthlyBranch, HeavenlyStem
from ichingpy.model.sexagenary_cycle import SexagenaryCycle


def test_sexagenary_cycle_raise_value_error_for_invalid_pair():
    with pytest.raises(ValueError):
        _ = SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Chou)


def test_sexagenary_cycle_english_repr():
    SexagenaryCycle.set_language("en")
    sexagenary_cycle = SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Zi)
    assert repr(sexagenary_cycle) == "Jia(1) Zi(1)"
    SexagenaryCycle.set_language("zh")


def test_sexagenary_cycle_can_to_int():
    sexagenary_cycle = SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Zi)
    assert int(sexagenary_cycle) == 1


def test_sexagenary_cycle_can_add():
    jia_zi = SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Zi)
    yi_chou = SexagenaryCycle(HeavenlyStem.Yi, EarthlyBranch.Chou)
    assert jia_zi + yi_chou == SexagenaryCycle(HeavenlyStem.Bing, EarthlyBranch.Yin)


@pytest.mark.parametrize(
    "cycle, expected_void",
    [
        (
            SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Zi),
            (EarthlyBranch.Xu, EarthlyBranch.Hai),
        ),  # 甲子旬 → 戌亥空
        (
            SexagenaryCycle(HeavenlyStem.Yi, EarthlyBranch.Chou),
            (EarthlyBranch.Xu, EarthlyBranch.Hai),
        ),  # 甲子旬 → 戌亥空
        (
            SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Xu),
            (EarthlyBranch.Shen, EarthlyBranch.You),
        ),  # 甲戌旬 → 申酉空
        (
            SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Shen),
            (EarthlyBranch.Wu, EarthlyBranch.Wei),
        ),  # 甲申旬 → 午未空
        (
            SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Wu),
            (EarthlyBranch.Chen, EarthlyBranch.Si),
        ),  # 甲午旬 → 辰巳空
        (
            SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Chen),
            (EarthlyBranch.Yin, EarthlyBranch.Mao),
        ),  # 甲辰旬 → 寅卯空
        (
            SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Yin),
            (EarthlyBranch.Zi, EarthlyBranch.Chou),
        ),  # 甲寅旬 → 子丑空
    ],
)
def test_kong_wang_all_xun(cycle, expected_void):
    assert cycle.kong_wang() == expected_void


def test_kong_wang_non_xun_shou():
    # 乙亥 is in 甲戌旬 (stem offset=1, branch Hai-1=Xu) → void is 申酉
    yi_hai = SexagenaryCycle(HeavenlyStem.Yi, EarthlyBranch.Hai)
    assert yi_hai.kong_wang() == (EarthlyBranch.Shen, EarthlyBranch.You)


def test_sexagenary_cycle_value_is_its_position():
    assert [SexagenaryCycle.from_int(n).value for n in range(1, 61)] == list(range(1, 61))
    assert SexagenaryCycle(HeavenlyStem.Gui, EarthlyBranch.Hai).value == 60


def test_sexagenary_cycle_equality_and_hash():
    jia_zi = SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Zi)
    assert jia_zi != None  # noqa: E711
    assert jia_zi != 1
    assert {jia_zi, jia_zi + 60, jia_zi + 1} == {jia_zi, jia_zi + 1}


def test_sexagenary_cycle_is_read_only():
    jia_zi = SexagenaryCycle(HeavenlyStem.Jia, EarthlyBranch.Zi)
    with pytest.raises(AttributeError):
        jia_zi.stem = HeavenlyStem.Bing  # type: ignore[misc]
    with pytest.raises(AttributeError):
        jia_zi.branch = EarthlyBranch.Yin  # type: ignore[misc]


# 六甲旬空: 甲子旬戌亥空，甲戌旬申酉空，甲申旬午未空，甲午旬辰巳空，甲辰旬寅卯空，甲寅旬子丑空
XUN_VOID = ["戌亥", "申酉", "午未", "辰巳", "寅卯", "子丑"]


@pytest.mark.parametrize("value", range(1, 61))
def test_kong_wang_for_every_day(value: int):
    cycle = SexagenaryCycle.from_int(value)
    assert "".join(branch.label for branch in cycle.kong_wang()) == XUN_VOID[(value - 1) // 10]
