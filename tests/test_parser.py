import pytest
from olive_branch.parsing.lexer import Lexer
from olive_branch.parsing.parser import Parser
from olive_branch.verses import VerseCollection
from tests.cases import LEXER_PARSER_CASES

@pytest.mark.parametrize("case", LEXER_PARSER_CASES)
def test_lexer(case):
    assert Lexer.lex(case.string) == case.token_list

@pytest.mark.parametrize("case", LEXER_PARSER_CASES)
def test_parser(case):
    assert Parser._parse_tokens(case.token_list) == case.verse_list

@pytest.mark.parametrize("case", LEXER_PARSER_CASES)
def test_verse_collection_constructor(case):
    assert VerseCollection(case.verse_list) == case.verse_collection

    assert VerseCollection(case.verse_list, assume_verses_are_sorted=True)._verses == case.verse_list
