from dataclasses import dataclass
import pytest
from olive_branch.references import ScriptureReference
from tests.cases import TestCase

@dataclass(kw_only=True)
class JoiningTestCase(TestCase):
    ref_1: str
    ref_2: str
    joined_ref: str

JOINING_TEST_CASES = (
    JoiningTestCase(
        ref_1="Alma",
        ref_2="1 Ne",
        joined_ref="1 Ne; Alma"
    ),
    JoiningTestCase(
        ref_1="Helaman 2:4-5:8",
        ref_2="Helaman 5:1-6:7",
        joined_ref="Helaman 2:4-6:7"
    ),
    JoiningTestCase(
        ref_1="Enos 1",
        ref_2="Jacob 2-Words of Mormon 1",
        joined_ref="Jacob 2-Words of Mormon 1"
    ),
    JoiningTestCase(
        ref_1="Hel. 2-10",
        ref_2="Mosiah 2-5",
        joined_ref="Mosiah 2-5; Hel. 2-10"
    ),
    JoiningTestCase(
        ref_1="Mosiah 15:1; 1 Nephi 11:18-23",
        ref_2="Hel. 14:4",
        joined_ref="1 Ne. 11:18-23; Mosiah 15:1; Hel. 14:4"
    )
)

@pytest.mark.parametrize("case", JOINING_TEST_CASES)
def test_joining(case: JoiningTestCase):
    case.print()

    ref_1 = ScriptureReference(case.ref_1)

    ref_2_as_ref = ScriptureReference(case.ref_2)
    ref_2_as_str = case.ref_2

    joined_ref = ScriptureReference(case.joined_ref)

    assert ref_1.join(ref_2_as_ref) == joined_ref
    assert ref_1.join(ref_2_as_str) == joined_ref
