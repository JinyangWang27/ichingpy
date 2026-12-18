"""用神, 元神, 忌神, 仇神, 两现, 飞伏 and 伏神得出, against independent tables from 《增删卜易》."""

import json

import pytest
from test_six_lines_changes import ADVANCES, RETREATS, relation, stage
from test_six_lines_chart import (
    BRANCH_PHASES,
    BRANCHES,
    CLASHES,
    GENERATES,
    HEXAGRAMS,
    OVERCOMES,
    PALACE_PHASES,
    PALACES,
    RELATIVES,
    create_hexagram,
    day_pillar,
    flip,
    is_weak,
    month_pillar,
    stems_and_branches,
    void_branches,
)

import ichingpy as icp
from ichingpy.divination.six_lines_chart import SixLinesChart
from ichingpy.divination.six_lines_rules import AbsentUseful, SixLinesRules, UsefulChoice
from ichingpy.enum.mixed_enum import MixEnum

FIRST_HEXAGRAMS = {palace: hexagrams.split()[0] for palace, hexagrams in PALACES.items()}
RELATIVE_NAMES = ("父母", "兄弟", "官鬼", "妻财", "子孙")
TARGETS = {**{relative.label: relative for relative in icp.SixRelative}, "世": icp.HexagramRole.SUBJECT}
TARGETS["应"] = icp.HexagramRole.OBJECT
FORMER = {after: before for before, after in GENERATES.items()}  # the phase that generates each phase


def role(phase: str, useful: str) -> str | None:
    """用神元神忌神仇神章: 元神者，生用神之爻; 忌神者，克用神之爻; 仇神者，克制元神…反生忌神."""
    if phase == FORMER[useful]:
        return "元神"
    if OVERCOMES[phase] == useful:
        return "忌神"
    if OVERCOMES[phase] == FORMER[useful]:
        return "仇神"
    return None


def label(value: MixEnum | None) -> str | None:
    return value.label if value is not None else None


def labels(values: tuple[MixEnum, ...]) -> list[str]:
    return [value.label for value in values]


def response(subject: int) -> int:
    return (subject + 2) % 6 + 1


def expected_useful(palace: str, names: str, subject: int, target: str) -> tuple[str, str, tuple[int, ...]]:
    """The phase of the useful god, where it is (上卦 or 伏神, before the day and the month), and its positions."""
    branches = [b[1] for b in stems_and_branches(names)]
    relatives = [RELATIVES[PALACE_PHASES[palace]][BRANCH_PHASES[b]] for b in branches]
    if target in ("世", "应"):
        position = subject if target == "世" else response(subject)
        return BRANCH_PHASES[branches[position - 1]], "上卦", (position,)
    if target in relatives:
        positions = tuple(i for i, relative in enumerate(relatives, start=1) if relative == target)
        return BRANCH_PHASES[branches[positions[0] - 1]], "上卦", positions
    first = [b[1] for b in stems_and_branches(FIRST_HEXAGRAMS[palace])]
    first_relatives = [RELATIVES[PALACE_PHASES[palace]][BRANCH_PHASES[b]] for b in first]
    position = first_relatives.index(target) + 1  # 飞伏神章: 须于本宫首卦寻之
    return BRANCH_PHASES[first[position - 1]], "伏神", (position,)


def test_roles_cover_the_five_phases():
    for useful in "金木水火土":
        roles = [role(phase, useful) for phase in "金木水火土"]
        assert sorted(r for r in roles if r) == ["仇神", "元神", "忌神"]
        assert role(useful, useful) is None and role(GENERATES[useful], useful) is None  # 比和 and 泄气


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_useful_god_and_roles_for_every_relative_and_hexagram(palace: str, names: str, subject: int):
    """Without pillars: the 用神 is on the lines, or under them (伏神), and the other lines take roles by phase."""
    engine = icp.SixLinesDivinationEngine()
    branches = [b[1] for b in stems_and_branches(names)]
    for target, value in TARGETS.items():
        for changing in ((), (1,)):
            chart = engine.interpret(create_hexagram(names, changing=changing), useful_god=value)
            useful, source, positions = expected_useful(palace, names, subject, target)
            assert chart.useful_god is not None
            assert chart.useful_god.target is value
            assert chart.useful_god.phase.label == useful
            assert chart.useful_god.source.label == source
            assert chart.useful_god.positions == positions
            if len(positions) == 1:
                chosen: int | None = positions[0]
            else:  # 两现 without pillars: only a changing line (舍其静爻而用动爻) tells them apart
                chosen = 1 if 1 in positions and changing else None
            assert chart.useful_god.chosen == chosen, (names, target, changing)
            for i, line in enumerate(chart.lines, start=1):
                expected = (
                    "用神" if source == "上卦" and i in positions else role(BRANCH_PHASES[branches[i - 1]], useful)
                )
                assert label(line.god) == expected, (names, target, i)
                assert line.god_state is None  # no pillars
                if line.hidden is not None:
                    is_useful = source == "伏神" and i == positions[0]
                    expected = "用神" if is_useful else role(BRANCH_PHASES[line.hidden.branch.label], useful)
                    assert label(line.hidden.god) == expected, (names, target, i)
                    assert line.hidden.emergence == () and line.hidden.obstruction == ()
                    assert line.hidden.can_emerge is None
            if chart.transformed is not None:
                assert chart.transformed.useful_god is None
                assert all(line.god is None for line in chart.transformed.lines)
    assert all(line.god is None for line in engine.interpret(create_hexagram(names)).lines)


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_flying_and_hidden_relation_for_every_hexagram(palace: str, names: str, subject: int):
    """飞伏神章: 飞来生伏, 飞来克伏, 伏去生飞 (泄气), and the rest, by phase."""
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names))
    for line in chart.lines:
        if line.hidden is None:
            continue
        hidden, flying = BRANCH_PHASES[line.hidden.branch.label], BRANCH_PHASES[line.branch.label]
        if hidden == flying:
            expected = "比和"
        elif GENERATES[flying] == hidden:
            expected = "飞生伏"
        elif OVERCOMES[flying] == hidden:
            expected = "飞克伏"
        elif GENERATES[hidden] == flying:
            expected = "伏生飞"
        else:
            assert OVERCOMES[hidden] == flying
            expected = "伏克飞"
        assert label(line.hidden.flying_relation) == expected


@pytest.mark.parametrize("month", list(BRANCHES))
def test_absent_useful_god_is_the_day_the_month_or_the_hidden_line(month: str):
    """飞伏神章: 用神不现者，即以日月为用神。倘日月非用神，须于本宫首卦寻之."""
    engine = icp.SixLinesDivinationEngine()
    hidden_only = icp.SixLinesDivinationEngine(rules=SixLinesRules(absent_useful=AbsentUseful.HIDDEN))
    days = [month_pillar(branch) for branch in BRANCHES]  # a day for each branch; its stem does not matter here
    for palace, names, subject in HEXAGRAMS:
        branches = [b[1] for b in stems_and_branches(names)]
        present = {RELATIVES[PALACE_PHASES[palace]][BRANCH_PHASES[b]] for b in branches}
        for target in set(RELATIVE_NAMES) - present:
            useful, _, positions = expected_useful(palace, names, subject, target)
            for day in days:
                d = repr(day)[1]
                chart = engine.interpret(
                    create_hexagram(names), day, month_pillar=month_pillar(month), useful_god=TARGETS[target]
                )
                assert chart.useful_god is not None
                if BRANCH_PHASES[d] == useful:
                    expected = ("日辰", (), None)
                elif BRANCH_PHASES[month] == useful:
                    expected = ("月建", (), None)
                else:
                    expected = ("伏神", positions, positions[0])
                assert (chart.useful_god.source.label, chart.useful_god.positions, chart.useful_god.chosen) == expected
                hidden = chart.lines[positions[0] - 1].hidden
                assert hidden is not None
                assert label(hidden.god) == ("用神" if expected[0] == "伏神" else None)
                assert all(line.god is None or line.god.label != "用神" for line in chart.lines)
                other = hidden_only.interpret(
                    create_hexagram(names), day, month_pillar=month_pillar(month), useful_god=TARGETS[target]
                )
                assert other.useful_god is not None and other.useful_god.source.label == "伏神"


def hidden_cases(hidden: str, flying: str, moving: list[str], day: str, month: str) -> tuple[list[str], list[str]]:
    """飞伏神章: the six cases of 伏神有用 and the five of 伏神终不得出, for branches on a day (stem and branch)."""
    phase, flying_phase, d = BRANCH_PHASES[hidden], BRANCH_PHASES[flying], day[1]
    weak = is_weak(hidden, month)
    by_pillar = any(GENERATES[BRANCH_PHASES[p]] == phase for p in (d, month))
    by_flying = GENERATES[flying_phase] == phase
    by_moving = any(GENERATES[BRANCH_PHASES[m]] == phase for m in moving)
    attacked = any(CLASHES[a] == flying or OVERCOMES[BRANCH_PHASES[a]] == flying_phase for a in (d, month, *moving))
    flying_weak = flying in void_branches(day) or CLASHES[flying] == month or is_weak(flying, month)
    flying_weak |= stage(flying_phase, d) in ("墓", "绝")
    emergence = [
        name
        for name, applies in (
            ("得日月生", by_pillar),
            ("旺相", not weak),
            ("得飞神生", by_flying),
            ("得动爻生", by_moving),
            ("日月动爻冲克飞神", attacked),
            ("飞神空破休囚墓绝", flying_weak),
        )
        if applies
    ]
    supported = by_pillar or by_flying or by_moving or BRANCH_PHASES[d] == phase
    obstruction = [
        name
        for name, applies in (
            ("休囚无气", weak and not supported),
            ("被日月冲克", any(CLASHES[p] == hidden or OVERCOMES[BRANCH_PHASES[p]] == phase for p in (d, month))),
            ("被旺相飞神克", not is_weak(flying, month) and OVERCOMES[flying_phase] == phase),
            ("墓绝于日月飞爻", any(stage(phase, b) in ("墓", "绝") for b in (d, month, flying))),
            ("休囚值空破", weak and (hidden in void_branches(day) or CLASHES[hidden] == month)),
        )
        if applies
    ]
    return emergence, obstruction


def god_state(
    index: int,
    branches: list[str],
    changed: list[str],
    changing: tuple[int, ...],
    gods: list[str | None],
    day: str,
    month: str,
) -> tuple[list[str], list[str], bool | None]:
    """元神忌神衰旺章: the cases where a 元神 can or cannot generate the 用神, and a 忌神 can or cannot overcome it."""
    b, c, d = branches[index], changed[index], day[1]
    phase, is_changing, is_source = BRANCH_PHASES[b], index + 1 in changing, gods[index] == "元神"
    others = [i for i in changing if i != index + 1]
    moving = [branches[i - 1] for i in others]
    moving_gods = {gods[i - 1] for i in others}
    weak = is_weak(b, month)
    void, broken = b in void_branches(day), CLASHES[b] == month
    supported = any(BRANCH_PHASES[s] == phase or GENERATES[BRANCH_PHASES[s]] == phase for s in (d, month, *moving))
    hurt = any(OVERCOMES[BRANCH_PHASES[a]] == phase for a in (d, month, *moving))
    tomb = stage(phase, d) == "墓" or any(stage(phase, m) == "墓" for m in moving)  # 日墓, 动墓
    tomb |= is_changing and stage(phase, c) == "墓"  # 化墓
    ruin = is_changing and (
        stage(phase, c) == "绝" or relation(phase, BRANCH_PHASES[c]) == "回头克" or c in (CLASHES[month], CLASHES[d])
    )
    cases = (
        ("旺相或得生扶", not weak or b in (d, month) or supported),
        ("化回头生或化进神", is_changing and (relation(phase, BRANCH_PHASES[c]) == "回头生" or b + c in ADVANCES)),
        ("长生帝旺于日辰", stage(phase, d) in ("长生", "帝旺")),
        ("与忌神同动", is_source and is_changing and "忌神" in moving_gods),
        ("与仇神同动", not is_source and is_changing and "仇神" in moving_gods),
        ("旺动临空化空", not weak and is_changing and (void or c in void_branches(day))),
        ("休囚被伤克", weak and hurt),
        ("休囚逢空破", is_source and weak and (void or broken)),
        ("静临空破", not is_source and not is_changing and (void or broken)),
        ("衰动化退神", weak and is_changing and b + c in RETREATS),
        ("衰而又绝", weak and stage(phase, d) == "绝"),
        ("入三墓", tomb),
        ("化绝化克化破化散", ruin and (weak or not is_source)),
        ("与元神同动", not is_source and is_changing and "元神" in moving_gods),
    )
    able = [name for name, applies in cases[:6] if applies]
    unable = [name for name, applies in cases[6:] if applies]
    if able and unable:
        return able, unable, None
    if able or unable:
        return able, unable, bool(able)
    return able, unable, False if is_source else None


def useful_key(
    index: int, branches: list[str], changed: list[str], changing: tuple[int, ...], day: str, month: str, rule: str
) -> tuple[bool, ...]:
    """两现章, 古法: 舍其休囚而用旺相，舍其静爻而用动爻，舍其月破而用不破，舍其旬空而用不空，舍其被伤而用不伤.
    野鹤 (取空取破): 舍其不空而用旬空，舍其不破而用月破, then 古法. A line is hurt by the day, the month, another
    changing line, or its own changed line (回头克)."""
    b, phase, is_changing = branches[index], BRANCH_PHASES[branches[index]], index + 1 in changing
    attackers = [day[1], month, *(branches[i - 1] for i in changing if i != index + 1)]
    hurt = any(OVERCOMES[BRANCH_PHASES[a]] == phase for a in attackers)
    hurt |= is_changing and relation(phase, BRANCH_PHASES[changed[index]]) == "回头克"
    void, broken = b in void_branches(day), CLASHES[b] == month
    classical = (not is_weak(b, month), is_changing, not broken, not void, not hurt)
    return classical if rule == "古法" else (void, broken, *classical)


# Casts with hidden lines, changing flying lines and changing lines of several relatives
CASTS = (
    ("乾巽", (2, 5)),
    ("巽兑", (1, 4, 6)),
    ("坤震", (3,)),
    ("离坎", (2, 3)),
    ("艮兑", (1, 6)),
    ("坎离", (4, 5)),
    ("震巽", (1, 2, 3)),
    ("兑艮", (5, 6)),
    ("坤坎", (2, 4, 5, 6)),
    ("巽乾", (3, 4)),
)
PALACE_OF = {names: palace for palace, names, _ in HEXAGRAMS}
SUBJECT_OF = {names: subject for _, names, subject in HEXAGRAMS}


def check_cast(chart: SixLinesChart, names: str, changing: tuple[int, ...], target: str, day: str, month: str) -> None:
    palace, subject = PALACE_OF[names], SUBJECT_OF[names]
    branches = [b[1] for b in stems_and_branches(names)]
    changed = [b[1] for b in stems_and_branches(flip(names, changing))]
    useful, _, _ = expected_useful(palace, names, subject, target)
    gods = [label(line.god) for line in chart.lines]
    for i, line in enumerate(chart.lines):
        if gods[i] in ("元神", "忌神"):
            assert line.god_state is not None
            state = (labels(line.god_state.able), labels(line.god_state.unable), line.god_state.is_able)
            assert state == god_state(i, branches, changed, changing, gods, day, month), (names, target, day, i + 1)
        else:
            assert line.god_state is None
        if line.hidden is not None:
            moving = [branches[j - 1] for j in changing if j != i + 1]
            emergence, obstruction = hidden_cases(line.hidden.branch.label, branches[i], moving, day, month)
            assert labels(line.hidden.emergence) == emergence, (names, day, month, i + 1)
            assert labels(line.hidden.obstruction) == obstruction, (names, day, month, i + 1)
            assert line.hidden.can_emerge == (bool(emergence) and not obstruction)
    assert chart.useful_god is not None
    positions = chart.useful_god.positions
    if chart.useful_god.source.label == "上卦" and len(positions) > 1:
        keys = {p: useful_key(p - 1, branches, changed, changing, day, month, "古法") for p in positions}
        best = [p for p, key in keys.items() if key == max(keys.values())]
        assert chart.useful_god.chosen == (best[0] if len(best) == 1 else None), (names, target, day, month)
    assert chart.useful_god.phase.label == useful


@pytest.mark.parametrize("month", list(BRANCHES))
def test_gods_hidden_lines_and_two_appearances_for_every_month_and_day(month: str):
    engine = icp.SixLinesDivinationEngine()
    void_first = icp.SixLinesDivinationEngine(rules=SixLinesRules(useful_choice=UsefulChoice.VOID_OR_BROKEN))
    for value in range(1, 61):
        day = icp.SexagenaryCycle.from_int(value)
        for names, changing in CASTS:
            hexagram = create_hexagram(names, changing=changing)
            for target in (*RELATIVE_NAMES, "世"):
                chart = engine.interpret(hexagram, day, month_pillar=month_pillar(month), useful_god=TARGETS[target])
                check_cast(chart, names, changing, target, repr(day), month)
                assert chart.useful_god is not None
                if len(chart.useful_god.positions) > 1:
                    branches = [b[1] for b in stems_and_branches(names)]
                    changed = [b[1] for b in stems_and_branches(flip(names, changing))]
                    keys = {
                        p: useful_key(p - 1, branches, changed, changing, repr(day), month, "取空取破")
                        for p in chart.useful_god.positions
                    }
                    best = [p for p, key in keys.items() if key == max(keys.values())]
                    other = void_first.interpret(
                        hexagram, day, month_pillar=month_pillar(month), useful_god=TARGETS[target]
                    )
                    assert other.useful_god is not None
                    assert other.useful_god.chosen == (best[0] if len(best) == 1 else None)


@pytest.mark.parametrize(
    "names, changing, month, day, target, positions, classical, void_or_broken",
    [
        # 两现章: 未月庚子日，占财，得风天小畜。辰土财爻旬空，未土财爻不空 … 果于辰日得财 (取空)
        ("巽乾", (), "未", "庚子", "妻财", (3, 4), 4, 3),
        # 两现章: 未月甲午日，占功名，得地水师之风水涣。官鬼辰土旬空，丑土月破 … 辰年出空 (取空)
        ("坤坎", (5, 6), "未", "甲午", "官鬼", (2, 4), 2, 2),
        # 两现章: 亥月丙午日，得雷地豫之雷泽归妹。子孙三现 … 巳火月破 (取破); the third is the changed 巳
        ("震坤", (1, 2), "亥", "丙午", "子孙", (2, 4), 2, 2),
    ],
)
def test_two_appearances_in_the_examples_of_the_book(
    names: str,
    changing: tuple[int, ...],
    month: str,
    day: str,
    target: str,
    positions: tuple[int, ...],
    classical: int,
    void_or_broken: int,
):
    hexagram = create_hexagram(names, changing=changing)
    for rule, expected in ((UsefulChoice.CLASSICAL, classical), (UsefulChoice.VOID_OR_BROKEN, void_or_broken)):
        engine = icp.SixLinesDivinationEngine(rules=SixLinesRules(useful_choice=rule))
        chart = engine.interpret(
            hexagram, day_pillar(day), month_pillar=month_pillar(month), useful_god=TARGETS[target]
        )
        assert chart.useful_god is not None
        assert chart.useful_god.positions == positions
        assert chart.useful_god.chosen == expected, rule


def test_useful_god_of_the_subject_and_the_hidden_line_in_a_chart():
    # 天风姤 (乾宫, 世 on 1) on 甲寅 in a 巳 month: 妻财 is missing, and hides under 子孙亥水 on line 2
    engine = icp.SixLinesDivinationEngine()
    hexagram = create_hexagram("乾巽")
    chart = engine.interpret(
        hexagram, day_pillar("甲寅"), month_pillar=month_pillar("巳"), useful_god=icp.SixRelative.WEALTH
    )
    assert chart.useful_god is not None
    assert chart.useful_god.source is icp.UsefulSource.DAY  # 寅木 is the day
    hidden = chart.lines[1].hidden
    assert hidden is not None and hidden.god is None  # the day is taken, so the hidden 妻财 is not marked
    chart = engine.interpret(
        hexagram, day_pillar("甲子"), month_pillar=month_pillar("巳"), useful_god=icp.SixRelative.WEALTH
    )
    assert chart.useful_god is not None and chart.useful_god.source is icp.UsefulSource.HIDDEN
    hidden = chart.lines[1].hidden
    assert hidden is not None and hidden.god is icp.GodRole.USEFUL
    assert hidden.flying_relation is icp.FlyingRelation.FLYING_GENERATES  # 亥水生寅木
    subject = engine.interpret(hexagram, useful_god=icp.HexagramRole.SUBJECT)
    assert subject.useful_god is not None and subject.useful_god.positions == (1,)
    assert [label(line.god) for line in subject.lines] == ["用神", "仇神", None, "元神", None, None]


def test_to_dict_and_render_of_the_useful_god():
    engine = icp.SixLinesDivinationEngine()
    chart = engine.interpret(
        create_hexagram("坤坎", changing=(5, 6)),
        day_pillar("甲午"),
        month_pillar=month_pillar("未"),
        useful_god=icp.SixRelative.OFFICIALS,
    )
    result = chart.to_dict()
    json.dumps(result)
    assert result["useful_god"] == {
        "target": {"name": "OFFICIALS", "value": 3, "label": "官鬼"},
        "phase": {"name": "EARTH", "value": 5, "label": "土"},
        "source": {"name": "LINE", "value": 1, "label": "上卦"},
        "positions": [2, 4],
        "chosen": 2,
    }
    assert result["lines"][1]["god"]["label"] == "用神"
    assert result["transformed"]["useful_god"] is None
    source = result["lines"][2]  # 世 午火 generates the 官鬼 土
    assert source["god"]["label"] == "元神"
    assert source["god_state"] == {
        "able": [
            {"name": "STRONG", "value": 1, "label": "旺相或得生扶"},
            {"name": "LONG_LIFE_OR_PEAK", "value": 3, "label": "长生帝旺于日辰"},
        ],
        "unable": [{"name": "WEAK_AND_HURT", "value": 11, "label": "休囚被伤克"}],
        "is_able": None,
    }
    rendered = chart.render().splitlines()  # the top line first
    assert rendered[1].endswith("仇神 化绝 反吟")
    assert rendered[2].endswith("用神 月破")
    assert rendered[3].endswith("世 元神")
    assert rendered[4].endswith("用神 假空")
    assert rendered[5].endswith("忌神")
    assert chart.render(lang="en").splitlines()[3].endswith("SUBJECT SOURCE")
    hidden = engine.interpret(
        create_hexagram("乾巽"), day_pillar("甲子"), month_pillar=month_pillar("巳"), useful_god=icp.SixRelative.WEALTH
    ).to_dict()["lines"][1]["hidden"]
    json.dumps(hidden)
    assert hidden["god"]["label"] == "用神"
    assert hidden["flying_relation"]["label"] == "飞生伏"
    assert isinstance(hidden["emergence"], list) and isinstance(hidden["obstruction"], list)
    assert isinstance(hidden["can_emerge"], bool)
