from dataclasses import dataclass, field
import pytest
from olive_branch import ScriptureReference
from tests.utils import TestCase, compare_results

@dataclass(kw_only=True)
class SplittingTestCase(TestCase):
    full_ref: ScriptureReference
    refs_split_by_book: list[ScriptureReference] = field(default_factory=list)
    refs_split_by_chapter: list[ScriptureReference] = field(default_factory=list)

SPLITTING_TEST_CASE = (
    SplittingTestCase(
        full_ref=ScriptureReference("2 Nephi-Enos"),
        refs_split_by_book=[
            ScriptureReference("2 Nephi"),
            ScriptureReference("Jacob"),
            ScriptureReference("Enos")
        ]
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("1 Nephi; Jacob; Enos"),
        refs_split_by_book=[
            ScriptureReference("1 Nephi"),
            ScriptureReference("Jacob"),
            ScriptureReference("Enos")
        ]
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("1 Nephi 1-6; 7:2; 8; 1 Nephi 10-2 Nephi 1; 2 Nephi 3-Enos 1; Jarom 1:2; 1:4")
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("Alma 4-7"),
        refs_split_by_book=[
            ScriptureReference("Alma 4-7")
        ],
        refs_split_by_chapter=[
            ScriptureReference("Alma 4"),
            ScriptureReference("Alma 5"),
            ScriptureReference("Alma 6"),
            ScriptureReference("Alma 7")
        ],
    ),
    SplittingTestCase(
        full_ref=ScriptureReference(""),
        refs_split_by_book=[],
        refs_split_by_chapter=[]
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("Moroni 10:4, 24-34"),
        refs_split_by_book=[
            ScriptureReference("Moroni 10:4, 24-34")
        ],
        refs_split_by_chapter=[
            ScriptureReference("Moroni 10:4, 24-34")
        ]
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("Ether 4:5-Moroni 7:1"),
        refs_split_by_book=[
            ScriptureReference("Ether 4:5-15:34"),
            ScriptureReference("Moroni 1:1-7:1")
        ],
        refs_split_by_chapter=[
            ScriptureReference("Ether 4:5-19"),
            *[ScriptureReference(f"Ether {i}") for i in range(5, 16)],
            *[ScriptureReference(f"Moroni {i}") for i in range(1, 7)],
            ScriptureReference("Moroni 7:1")
        ]
    )
)

def splitting_tester(case: SplittingTestCase, *, split_by_book: bool):
    split_refs = case.refs_split_by_book if split_by_book else case.refs_split_by_chapter

    actual = case.full_ref.split_by_book_or_chapter(split_by_book=split_by_book)

    if split_refs:
        compare_results(
            case,
            expected=split_refs,
            actual=list(actual)
        )
    else:
        if split_by_book:
            prev_book = None

            for ref in actual:
                book = ref.first_verse.book

                assert ref.is_in_book(book)

                if prev_book is not None:
                    assert prev_book < book

                prev_book = book
        else:
            prev_book = None
            prev_chapter = 0

            for ref in actual:
                book = ref.first_verse.book
                chapter = ref.first_verse.chapter

                assert ref.is_in_chapter(book, chapter)
                assert prev_chapter < chapter or prev_book != book

                prev_book = book
                prev_chapter = chapter

@pytest.mark.parametrize("case", SPLITTING_TEST_CASE)
def test_splitting(case: SplittingTestCase):
    splitting_tester(case, split_by_book=True)

    splitting_tester(case, split_by_book=False)
