import pytest
from olive_branch.books import ALMA, ENOS, HELAMAN, MORONI, MOSIAH, OMNI, THIRD_NEPHI
from olive_branch.parsing.lexer import Lexer
from olive_branch.parsing.parser import Parser
from olive_branch.parsing.tokens import BookToken, ChapterToken, RangeToken, TokenList, VerseToken
from olive_branch.verses import Verse, VerseCollection, VerseRange

lexer_parser_cases = (
    (
        "Alma 3:4",
        TokenList.create_from_list([
            BookToken("Alma"),
            ChapterToken(3),
            VerseToken(4)
        ]),
        VerseCollection([
            Verse(ALMA, 3, 4)
        ], assume_verses_are_sorted=True)
    ),
    (
        "Omni",
        TokenList.create_from_list([
            BookToken("Omni")
        ]),
        VerseCollection([
            VerseRange(Verse(OMNI, 1, 1), Verse(OMNI, 1, 30))
        ], assume_verses_are_sorted=True)
    ),
    (
        "3 Ne. 8--11",
        TokenList.create_from_list([
            BookToken("3 Nephi"),
            RangeToken(ChapterToken),
            ChapterToken(8),
            ChapterToken(11)
        ]),
        VerseCollection([
            VerseRange(Verse(THIRD_NEPHI, 8, 1), Verse(THIRD_NEPHI, 11, 41))
        ], assume_verses_are_sorted=True)
    ),
    (
        " Enos 1:5-Hel.6: 24  ;Moroni    ",
        TokenList.create_from_list([
            RangeToken(BookToken),
            BookToken("Enos"),
            ChapterToken(1),
            VerseToken(5),
            BookToken("Helaman"),
            ChapterToken(6),
            VerseToken(24),
            BookToken("Moroni")
        ]),
        VerseCollection([
            VerseRange(Verse(ENOS, 1, 5), Verse(HELAMAN, 6, 24)),
            VerseRange(Verse(MORONI, 1, 1), Verse(MORONI, 10, 34))
        ], assume_verses_are_sorted=True)
    ),
    (
        "Mosiah 3:1-14:12",
        TokenList.create_from_list([
            BookToken("Mosiah"),
            RangeToken(ChapterToken),
            ChapterToken(3),
            VerseToken(1),
            ChapterToken(14),
            VerseToken(12)
        ]),
        VerseCollection([
            VerseRange(Verse(MOSIAH, 3, 1), Verse(MOSIAH, 14, 12))
        ], assume_verses_are_sorted=True)
    )
)

@pytest.mark.parametrize("input, expected, _", lexer_parser_cases)
def test_lexer(input: str, expected: TokenList, _):
    assert Lexer.lex(input) == expected

@pytest.mark.parametrize("input, _, expected", lexer_parser_cases)
def test_parser(input: str, _, expected: VerseCollection):
    assert Parser.parse(input) == expected
