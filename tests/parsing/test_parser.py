from olive_branch.parsing.lexer import parse
from olive_branch.parsing.tokens import TokenList

def test_parser_1():
    expected = TokenList()

    expected.add_book("Alma")
    expected.add_chapter(3)
    expected.add_verse(4)

    assert parse("Alma 3:4") == expected
