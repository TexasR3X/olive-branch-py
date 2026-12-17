import pytest
from olive_branch.parsing.lexer import Lexer
from olive_branch.parsing.parser import Parser
from olive_branch import ScriptureReference
from tests.cases import TEST_CASES, TestCase

@pytest.mark.parametrize("case", TEST_CASES)
def test_lexer(case: TestCase):
    case.print()

    actual = Lexer.lex(case.string)
    print(f"actual = {actual}")

    assert actual == case.token_list

@pytest.mark.parametrize("case", TEST_CASES)
def test_parser(case: TestCase):
    case.print()

    actual = Parser._parse_tokens(case.token_list)
    print(f"actual = {actual}")
    
    assert actual == case.verse_list

@pytest.mark.parametrize("case", TEST_CASES)
def test_create_from_verses(case: TestCase):
    case.print()

    actual = ScriptureReference.create_from_verses(case.verse_list)._verses
    print(f"actual = {actual}")
    
    assert actual == case.sorted_verse_list
