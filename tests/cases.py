class TestCase:
    __test__ = False

    def print(self):
        print("========== Test Case")

        for key, value in self.__dict__.items():
            print(f"{key} = {repr(value)}")

        print("========== Printed")

def compare_results[T](case: TestCase, *, expected: T, actual: T):
    case.print()

    print(f"expected = {expected}")
    print(f"actual = {actual}")

    assert expected == actual
