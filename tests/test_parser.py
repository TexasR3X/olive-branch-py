import pytest
from olive_branch.parsing.lexer import Lexer
from olive_branch.parsing.parser import Parser
from olive_branch.parsing.tokens import TokenList
from olive_branch.verses import VerseCollection
from tests.cases import LEXER_PARSER_CASES

@pytest.mark.parametrize("input, expected, _, __", LEXER_PARSER_CASES)
def test_lexer(input: str, expected: TokenList, _, __):
    assert Lexer.lex(input) == expected

@pytest.mark.parametrize("input, _, __, expected", LEXER_PARSER_CASES)
def test_parser(input: str, _, __, expected: VerseCollection):
    assert Parser.parse(input) == expected
