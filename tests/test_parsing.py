import pytest
from dataclasses import dataclass
from olive_branch.books import ALMA, ENOS, HELAMAN, MORMON, MORONI, MOSIAH, OMNI, THIRD_NEPHI, WORDS_OF_MORMON
from olive_branch.references import ScriptureReference
from olive_branch.parsing.lexer import Lexer
from olive_branch.parsing.parser import Parser
from olive_branch.parsing.tokens import BookToken, ChapterToken, RangeToken, TokenList, VerseToken
from olive_branch.verses import Verse, VerseRange
from tests.cases import TestCase

@dataclass(kw_only=True)
class ParsingTestCase(TestCase):
    string: str
    tokens: TokenList
    verses: list[Verse | VerseRange]
    organized_verses: list[Verse | VerseRange] = None # type: ignore

    def __post_init__(self):
        if self.organized_verses is None:
            self.organized_verses = self.verses

PARSING_TEST_CASES = (
    ParsingTestCase(
        string="Alma 3:4",
        tokens=TokenList([
            BookToken("Alma"),
            ChapterToken(3),
            VerseToken(4)
        ]),
        verses=[
            Verse(ALMA, 3, 4)
        ]
    ),
    ParsingTestCase(
        string="Omni",
        tokens=TokenList([
            BookToken("Omni")
        ]),
        verses=[
            VerseRange(Verse(OMNI, 1, 1), Verse(OMNI, 1, 30))
        ]
    ),
    ParsingTestCase(
        string="3 Ne. 8--11",
        tokens=TokenList([
            BookToken("3 Nephi"),
            RangeToken(ChapterToken),
            ChapterToken(8),
            ChapterToken(11)
        ]),
        verses=[
            VerseRange(Verse(THIRD_NEPHI, 8, 1), Verse(THIRD_NEPHI, 11, 41))
        ]
    ),
    ParsingTestCase(
        string=" Enos 1:5-Hel.6: 24  ;Moroni    ",
        tokens=TokenList([
            RangeToken(BookToken),
            BookToken("Enos"),
            ChapterToken(1),
            VerseToken(5),
            BookToken("Helaman"),
            ChapterToken(6),
            VerseToken(24),
            BookToken("Moroni")
        ]),
        verses=[
            VerseRange(Verse(ENOS, 1, 5), Verse(HELAMAN, 6, 24)),
            VerseRange(Verse(MORONI, 1, 1), Verse(MORONI, 10, 34))
        ]
    ),
    ParsingTestCase(
        string="Mosiah 3:1-14:12",
        tokens=TokenList([
            BookToken("Mosiah"),
            RangeToken(ChapterToken),
            ChapterToken(3),
            VerseToken(1),
            ChapterToken(14),
            VerseToken(12)
        ]),
        verses=[
            VerseRange(Verse(MOSIAH, 3, 1), Verse(MOSIAH, 14, 12))
        ]
    ),
    ParsingTestCase(
        string="Mormon 2-8; W of M",
        tokens=TokenList([
            BookToken("Mormon"),
            RangeToken(ChapterToken),
            ChapterToken(2),
            ChapterToken(8),
            BookToken("Words of Mormon")
        ]),
        verses=[
            VerseRange(Verse(MORMON, 2, 1), Verse(MORMON, 8, 41)),
            VerseRange(Verse(WORDS_OF_MORMON, 1, 1), Verse(WORDS_OF_MORMON, 1, 18))
        ],
        organized_verses=[
            VerseRange(Verse(WORDS_OF_MORMON, 1, 1), Verse(WORDS_OF_MORMON, 1, 18)),
            VerseRange(Verse(MORMON, 2, 1), Verse(MORMON, 8, 41))
        ]
    )
)

def compare_results[T](case: ParsingTestCase, *, expected: T, actual: T):
    case.print()

    print(f"expected = {expected}")
    print(f"actual = {actual}")

    assert expected == actual

@pytest.mark.parametrize("case", PARSING_TEST_CASES)
def test_lexer(case: ParsingTestCase):
    compare_results(
        case,
        expected=case.tokens,
        actual=Lexer.lex(case.string)
    )

@pytest.mark.parametrize("case", PARSING_TEST_CASES)
def test_parser(case: ParsingTestCase):
    compare_results(
        case,
        expected=case.verses,
        actual=Parser._parse_tokens(case.tokens)
    )

@pytest.mark.parametrize("case", PARSING_TEST_CASES)
def test_create_from_verses(case: ParsingTestCase):
    compare_results(
        case,
        expected=case.organized_verses,
        actual=ScriptureReference.create_from_verses(case.verses, copy_verses=True)._verses
    )

@pytest.mark.parametrize("case", PARSING_TEST_CASES)
def test_reference_init(case: ParsingTestCase):
    compare_results(
        case,
        expected=case.organized_verses,
        actual=ScriptureReference(case.string)._verses
    )
