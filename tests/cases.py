from olive_branch.books import ALMA, ENOS, HELAMAN, MORMON, MORONI, MOSIAH, OMNI, THIRD_NEPHI, WORDS_OF_MORMON
from olive_branch.parsing.tokens import BookToken, ChapterToken, RangeToken, TokenList, VerseToken
from olive_branch.verses import Verse, VerseRange

class TestCase:
    __test__ = False

    def __init__(
        self,
        *,
        string: str,
        token_list: TokenList,
        verse_list: list[Verse | VerseRange],
        sorted_verse_list: list[Verse | VerseRange] | None = None
    ):
        self.string = string
        self.token_list = token_list
        self.verse_list = verse_list
        self.sorted_verse_list = sorted_verse_list or verse_list

    def print(self):
        print("===== TestCase =====")
        print(f"string = {self.string}")
        print(f"token_list = {self.token_list}")
        print(f"verse_list = {self.verse_list}")
        print(f"sorted_verse_list = {self.sorted_verse_list}")
        print("===== Printed ======")

TEST_CASES = (
    TestCase(
        string="Alma 3:4",
        token_list=TokenList([
            BookToken("Alma"),
            ChapterToken(3),
            VerseToken(4)
        ]),
        verse_list=[
            Verse(ALMA, 3, 4)
        ]
    ),
    TestCase(
        string="Omni",
        token_list=TokenList([
            BookToken("Omni")
        ]),
        verse_list=[
            VerseRange(Verse(OMNI, 1, 1), Verse(OMNI, 1, 30))
        ]
    ),
    TestCase(
        string="3 Ne. 8--11",
        token_list=TokenList([
            BookToken("3 Nephi"),
            RangeToken(ChapterToken),
            ChapterToken(8),
            ChapterToken(11)
        ]),
        verse_list=[
            VerseRange(Verse(THIRD_NEPHI, 8, 1), Verse(THIRD_NEPHI, 11, 41))
        ]
    ),
    TestCase(
        string=" Enos 1:5-Hel.6: 24  ;Moroni    ",
        token_list=TokenList([
            RangeToken(BookToken),
            BookToken("Enos"),
            ChapterToken(1),
            VerseToken(5),
            BookToken("Helaman"),
            ChapterToken(6),
            VerseToken(24),
            BookToken("Moroni")
        ]),
        verse_list=[
            VerseRange(Verse(ENOS, 1, 5), Verse(HELAMAN, 6, 24)),
            VerseRange(Verse(MORONI, 1, 1), Verse(MORONI, 10, 34))
        ]
    ),
    TestCase(
        string="Mosiah 3:1-14:12",
        token_list=TokenList([
            BookToken("Mosiah"),
            RangeToken(ChapterToken),
            ChapterToken(3),
            VerseToken(1),
            ChapterToken(14),
            VerseToken(12)
        ]),
        verse_list=[
            VerseRange(Verse(MOSIAH, 3, 1), Verse(MOSIAH, 14, 12))
        ]
    ),
    TestCase(
        string="Mormon 2-8; W of M",
        token_list=TokenList([
            BookToken("Mormon"),
            RangeToken(ChapterToken),
            ChapterToken(2),
            ChapterToken(8),
            BookToken("Words of Mormon")
        ]),
        verse_list=[
            VerseRange(Verse(MORMON, 2, 1), Verse(MORMON, 8, 41)),
            VerseRange(Verse(WORDS_OF_MORMON, 1, 1), Verse(WORDS_OF_MORMON, 1, 18))
        ],
        sorted_verse_list=[
            VerseRange(Verse(WORDS_OF_MORMON, 1, 1), Verse(WORDS_OF_MORMON, 1, 18)),
            VerseRange(Verse(MORMON, 2, 1), Verse(MORMON, 8, 41))
        ]
    )
)
