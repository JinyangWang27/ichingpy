from ichingpy.enum.mixed_enum import MixEnum


class TimingStage(MixEnum):
    """When in the course of a matter a trigram of a Plum Blossom (梅花易数) chart comes into effect.

    《梅花易数》卷三 体用互变之诀: "卦用最紧，互次之，变卦又次之。故曰用为占之即应，互为中间之应，变为事占之终应".
    占卦诀 reads a trigram that generates the body (生体) the same way:
    "如生体是用卦，则事即成。生体是互卦，则渐成。生体是变卦，则稍迟耳". The body itself has no stage.
    """

    IMMEDIATE = 1, "即应"
    """The use trigram (用卦): the outcome at once ("用为占之即应", "事即成")."""
    MIDDLE = 2, "中间之应"
    """The nuclear trigrams (互卦): the middle of the matter ("互为中间之应", "渐成")."""
    FINAL = 3, "终应"
    """The transformed use (变卦): the end of the matter ("变为事占之终应", "稍迟")."""
