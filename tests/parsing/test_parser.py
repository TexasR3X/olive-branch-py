from olive_branch.parsing.lexer import parse
from olive_branch.parsing.tokens import ChapterToken, RangeToken, TokenList

def test_parser_1():
    expected = TokenList()

    expected.add_book("Alma")
    expected.add_chapter(3)
    expected.add_verse(4)

    assert parse("Alma 3:4") == expected

def test_parser_2():
    expected = TokenList()

    expected.add_book("3 Ne.")
    expected.tokens.append(RangeToken(ChapterToken))
    expected.add_chapter(8)
    expected.add_chapter(11)

    assert parse("3 Ne. 8--11") == expected
