from enum import Enum
from olive_branch.parsing.regexes import REGEX_NUM

class ScriptureReference:
    """
    Container for storing and working with scripture passages.

    Attributes:
        _verse_set (List[Verse | VerseRange]): The verses located in the passage.
    """

    # class _ExpectedSyntax(Enum):
    #     NAME = 0
    #     NUM = 1
    #     SPECIAL_CHAR = 2

    # def __init__(self, passage: str):
    #     ScriptureReference._parse(passage)

    # @staticmethod
    # def _parse(passage: str):
    #     it = StrIterator(passage)
    #     expected_syntax = ScriptureReference._ExpectedSyntax.NAME

    #     while it.not_done:
    #         it.skip_whitespace()

    #         cur_char = it.next()

    #         if expected_syntax == ScriptureReference._ExpectedSyntax.NAME:
    #             book = it.get_next_name()
