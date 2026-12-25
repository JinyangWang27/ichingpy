from ichingpy.enum.mixed_enum import MixEnum


class OmenKind(MixEnum):
    """The kinds of outside omens (外应, 十应) in Plum Blossom (梅花易数) that the book reads by a trigram or a phase.

    《梅花易数》卷二 十应目论: "外卦十应之目，则有天时、地理及写字等，其十一类之应，并以体卦为主，而随其所应以为用也".
    The kinds here are those it reads by the trigram or the phase of what is met. 时令 (the month) is the strength by
    season of the chart, and 言语 and 写字 are read by what they say, not by a trigram ("不论卦象"), so they are not
    kinds here.
    """

    OUTSIDE = 1, "外应"
    """A thing that comes into view during the cast (卷三 占卜十应诀):
    "占卜之际，偶见外物之来者，即看其物属何卦。如火得离、水得坎之类"."""
    WEATHER = 2, "天时"
    """The weather at the time of the cast: "晴明为离，雨雪为坎，风为巽，雷为震"."""
    PLACE = 3, "地理"
    """The place of the cast, such as "在江河溪涧池沼之上为坎"."""
    PERSON = 4, "人事"
    """A person met, by the trigram of the person: "老人为乾，老妇为坤，少男为艮，少女为兑"."""
    DIRECTION = 5, "方卦"
    """The direction of the one who comes to ask (方应): "看来占之人在何方位上". The relation to the body is that of
    占卜十应诀 ("宜生体卦，又宜与体比和"). 十应目论 also reads the direction against the use trigram ("而以用卦参详")
    and for the strength of a trigram that comes from it ("水从坤、艮来，则坎之卦气衰"), which the library does not
    give."""
    ANIMAL = 6, "动物"
    """An animal, by its trigram: "乾为马，坤为牛，震为龙，巽为鸡，坎为豕，离为雉，艮为狗，兑为羊"."""
    OBJECT = 7, "静物"
    """A thing that does not move, by its trigram or phase."""
    SOUND = 8, "声音"
    """A sound, by its trigram: "雷为震，风声为巽，雨声为坎"."""
    COLOUR = 9, "五色"
    """A colour, by its phase only: "五色不论卦象，但以所见之色推五行"."""
    DAY = 10, "日应"
    """The day of the cast, by the phase of its branch (卷三 占卜十应诀): "本日所属卦气如寅卯木、巳午火、申酉金、
    亥子水、辰戌丑未土也"."""


class OmenBearing(MixEnum):
    """Whether an outside omen comes toward the one who casts or goes away (向背).

    《梅花易数》卷二 向背: "其克体之卦，器物方来，其祸将至，去则祸散。其生体之卦，器物方来则吉，去则吉已过矣。其他应兆
    皆然". What the omen brings is still to come when it approaches, and has passed when it leaves.
    """

    APPROACHING = 1, "向"
    """The omen comes toward the one who casts: what it brings is still to come ("将至")."""
    LEAVING = 2, "背"
    """The omen goes away: what it brings has passed or is dispersed ("已过", "祸散")."""


class OmenForce(MixEnum):
    """How strongly an outside omen acts on the body, the real thing or only its form (真生真克).

    《梅花易数》卷三 体用生克之诀: "若外卦，则须明其真生真克之五行，以分轻重". A real fire overcomes 乾 and 兑 metal,
    but a red colour or a hollow shape does not ("真火能克金，形色则不能克"), and a lamp is real fire but slight
    ("一盏之灯，一炬之烛，虽曰真火，微细而轻，小不利耳"). The same holds for generation ("土能生金，瓦不能生也").
    """

    REAL = 1, "真"
    """The real thing, such as the fire of a stove or a kiln (炉中火，窑灶之火) or a sharp blade (快刀锐刃)."""
    FORM = 2, "形色"
    """Only the colour or the shape of the thing, which acts only lightly and cannot overcome: "形色则不能克",
    "能克则不吉，不能克则不顺而已", and for water by colour "终忌而不深害也"."""
    SLIGHT = 3, "微"
    """The real thing, but slight, which acts a little: "微细而轻，小不利耳"."""
