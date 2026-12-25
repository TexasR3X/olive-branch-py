from dataclasses import dataclass, field
import pytest
from olive_branch import ScriptureReference
from olive_branch.references import VerseReference
from tests.utils import TestCase, compare_results

@dataclass(kw_only=True)
class SplittingTestCase(TestCase):
    full_ref: ScriptureReference
    refs_split_by_book: list[ScriptureReference] = field(default_factory=list)
    refs_split_by_chapter: list[ScriptureReference] = field(default_factory=list)
    refs_split_by_verse: list[VerseReference] = field(default_factory=list)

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
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("Alma 5:60-7:2"),
        refs_split_by_book=[
            ScriptureReference("Alma 5:60-7:2")
        ],
        refs_split_by_chapter=[
            ScriptureReference("Alma 5:60-62"),
            ScriptureReference("Alma 6"),
            ScriptureReference("Alma 7:1-2")
        ],
        refs_split_by_verse=[
            VerseReference("Alma 5:60"),
            VerseReference("Alma 5:61"),
            VerseReference("Alma 5:62"),
            VerseReference("Alma 6:1"),
            VerseReference("Alma 6:2"),
            VerseReference("Alma 6:3"),
            VerseReference("Alma 6:4"),
            VerseReference("Alma 6:5"),
            VerseReference("Alma 6:6"),
            VerseReference("Alma 6:7"),
            VerseReference("Alma 6:8"),
            VerseReference("Alma 7:1"),
            VerseReference("Alma 7:2")
        ]
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("1 Ne. --- Moro.")
    ),
    SplittingTestCase(
        full_ref=ScriptureReference("Alma 5"),
        refs_split_by_book=[
            ScriptureReference("Alma 5")
        ],
        refs_split_by_chapter=[
            ScriptureReference("Alma 5")
        ],
        refs_split_by_verse=[
            VerseReference(f"Alma 5:{i}") for i in range(1, 63)
        ]
    )
)

@pytest.mark.parametrize("case", SPLITTING_TEST_CASE)
def test_splitting_by_book(case: SplittingTestCase):
    split_refs = case.refs_split_by_book
    actual = case.full_ref.split_by_book()

    if split_refs:
        compare_results(
            case,
            expected=split_refs,
            actual=list(actual)
        )
    else:
        prev_book = None

        for ref in actual:
            book = ref.first_verse.book._book

            if prev_book is not None:
                assert prev_book < book

            prev_book = book

@pytest.mark.parametrize("case", SPLITTING_TEST_CASE)
def test_splitting_by_chapter(case: SplittingTestCase):
    split_refs = case.refs_split_by_chapter
    actual = case.full_ref.split_by_chapter()

    if split_refs:
        compare_results(
            case,
            expected=split_refs,
            actual=list(actual)
        )
    else:
        prev_book = None
        prev_chapter_num = 0

        for ref in actual:
            book = ref.first_verse.book._book
            chapter_num = ref.first_verse.chapter_num

            assert prev_chapter_num < chapter_num or prev_book != book

            prev_book = book
            prev_chapter_num = chapter_num

@pytest.mark.parametrize("case", SPLITTING_TEST_CASE)
def test_splitting_by_verse(case: SplittingTestCase):
    split_refs = case.refs_split_by_verse
    actual = case.full_ref.split_by_verse()

    if split_refs:
        compare_results(
            case,
            expected=split_refs,
            actual=list(actual)
        )
    else:
        prev_verse = None

        for ref in actual:
            verse = ref._verse

            if prev_verse is not None:
                assert prev_verse < verse

            prev_verse = verse
