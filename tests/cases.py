from olive_branch.books import ALMA, ENOS, HELAMAN, MORONI, MOSIAH, OMNI, THIRD_NEPHI
from olive_branch.parsing.tokens import BookToken, ChapterToken, RangeToken, TokenList, VerseToken
from olive_branch.verses import Verse, VerseCollection, VerseRange

def create_lexer_parser_cases():
    original_lexer_parser_cases = (
        (
            "Alma 3:4",
            TokenList.create_from_list([
                BookToken("Alma"),
                ChapterToken(3),
                VerseToken(4)
            ]),
            [Verse(ALMA, 3, 4)]
        ),
        (
            "Omni",
            TokenList.create_from_list([
                BookToken("Omni")
            ]),
            [VerseRange(Verse(OMNI, 1, 1), Verse(OMNI, 1, 30))]
        ),
        (
            "3 Ne. 8--11",
            TokenList.create_from_list([
                BookToken("3 Nephi"),
                RangeToken(ChapterToken),
                ChapterToken(8),
                ChapterToken(11)
            ]),
            [VerseRange(Verse(THIRD_NEPHI, 8, 1), Verse(THIRD_NEPHI, 11, 41))]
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
            [
                VerseRange(Verse(ENOS, 1, 5), Verse(HELAMAN, 6, 24)),
                VerseRange(Verse(MORONI, 1, 1), Verse(MORONI, 10, 34))
            ]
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
            [VerseRange(Verse(MOSIAH, 3, 1), Verse(MOSIAH, 14, 12))]
        )
    )

    def add_verse_collection(case: tuple) -> tuple[str, TokenList, list[Verse | VerseRange], VerseCollection]:
        return *case, VerseCollection(case[2])

    return [add_verse_collection(case) for case in original_lexer_parser_cases]

LEXER_PARSER_CASES = create_lexer_parser_cases()
