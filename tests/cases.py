class TestCase:
    __test__ = False

    def print(self):
        print("========== Test Case")

        for key, value in self.__dict__.items():
            print(f"{key} = {repr(value)}")

        print("========== Printed")
