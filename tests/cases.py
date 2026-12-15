import functools
from dataclasses import dataclass
from olive_branch.books import ALMA, ENOS, HELAMAN, MORONI, MOSIAH, OMNI, THIRD_NEPHI
from olive_branch.parsing.tokens import BookToken, ChapterToken, RangeToken, Token, TokenList, VerseToken
from olive_branch.verses import Verse, VerseCollection, VerseRange

@dataclass(kw_only=True)
class TestCase:
    __test__ = False

    string: str
    list_of_tokens: list[Token]
    verse_list: list[Verse | VerseRange]

    @functools.cached_property
    def token_list(self):
        token_list = TokenList()

        token_list._tokens = self.list_of_tokens

        return token_list

    @functools.cached_property
    def verse_collection(self):
        return VerseCollection(self.verse_list)

LEXER_PARSER_CASES = [
    TestCase(
        string="Alma 3:4",
        list_of_tokens=[
            BookToken("Alma"),
            ChapterToken(3),
            VerseToken(4)
        ],
        verse_list=[
            Verse(ALMA, 3, 4)
        ]
    ),
    TestCase(
        string="Omni",
        list_of_tokens=[
            BookToken("Omni")
        ],
        verse_list=[
            VerseRange(Verse(OMNI, 1, 1), Verse(OMNI, 1, 30))
        ]
    ),
    TestCase(
        string="3 Ne. 8--11",
        list_of_tokens=[
            BookToken("3 Nephi"),
            RangeToken(ChapterToken),
            ChapterToken(8),
            ChapterToken(11)
        ],
        verse_list=[
            VerseRange(Verse(THIRD_NEPHI, 8, 1), Verse(THIRD_NEPHI, 11, 41))
        ]
    ),
    TestCase(
        string=" Enos 1:5-Hel.6: 24  ;Moroni    ",
        list_of_tokens=[
            RangeToken(BookToken),
            BookToken("Enos"),
            ChapterToken(1),
            VerseToken(5),
            BookToken("Helaman"),
            ChapterToken(6),
            VerseToken(24),
            BookToken("Moroni")
        ],
        verse_list=[
            VerseRange(Verse(ENOS, 1, 5), Verse(HELAMAN, 6, 24)),
            VerseRange(Verse(MORONI, 1, 1), Verse(MORONI, 10, 34))
        ]
    ),
    TestCase(
        string="Mosiah 3:1-14:12",
        list_of_tokens=[
            BookToken("Mosiah"),
            RangeToken(ChapterToken),
            ChapterToken(3),
            VerseToken(1),
            ChapterToken(14),
            VerseToken(12)
        ],
        verse_list=[
            VerseRange(Verse(MOSIAH, 3, 1), Verse(MOSIAH, 14, 12))
        ]
    )
]
