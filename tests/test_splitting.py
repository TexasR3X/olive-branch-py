from typing import Literal
import pytest
from olive_branch import ScriptureReference
from tests.utils import TestCase, compare_results

class SplittingTestCase(TestCase):
    def __init__(self, *, split_by: Literal["BOOK", "CHAPTER"], full_ref: ScriptureReference, split_ref: list[ScriptureReference]):
        self.split_by = split_by
        self.full_ref = full_ref
        self.split_ref = split_ref

SPLITTING_TEST_CASE = (
    SplittingTestCase(
        split_by="BOOK",
        full_ref=ScriptureReference("2 Nephi-Enos"),
        split_ref=[
            ScriptureReference("2 Nephi"),
            ScriptureReference("Jacob"),
            ScriptureReference("Enos")
        ]
    ),
    SplittingTestCase(
        split_by="BOOK",
        full_ref=ScriptureReference("1 Nephi; Jacob; Enos"),
        split_ref=[
            ScriptureReference("1 Nephi"),
            ScriptureReference("Jacob"),
            ScriptureReference("Enos")
        ]
    )
)

@pytest.mark.parametrize("case", SPLITTING_TEST_CASE)
def test_lexer(case: SplittingTestCase):
    if case.split_by == "BOOK":
        actual = list(case.full_ref.split_by_book())
    else:
        actual = list(case.full_ref.split_by_chapter())

    compare_results(
        case,
        expected=case.split_ref,
        actual=actual
    )
