from olive_branch.utils import add_exception_functionality
from olive_branch.parsing.regexes import REGEX_ALPHA_WHITESPACE_OR_DOT, REGEX_NUM, REGEX_WHITESPACE

class StringIterator:
    def __init__(self, string: str):
        self.str = string
        self._index = 0

    def peak(self):
        return self.str[self._index]

    def next(self):
        cur_char = self.peak()

        self._index += 1

        return cur_char

    def skip_whitespace(self):
        while self.not_done and REGEX_WHITESPACE.fullmatch(self.peak()):
            self._index += 1

    @add_exception_functionality
    def get_name(self, *, ex: Exception | None = None):
        self.skip_whitespace()

        index_before = self._index

        num_prefix = self._get_num_helper()

        self.skip_whitespace()

        if rest_of_name := self._get_name_helper():
            return num_prefix + rest_of_name

        self._index = index_before

        return None

    def _get_name_helper(self) -> str:
        if self.not_done and REGEX_ALPHA_WHITESPACE_OR_DOT.fullmatch(self.peak()):
            return self.next() + self._get_name_helper()

        return ""

    @add_exception_functionality
    def get_num(self, *, ex: Exception | None = None):
        self.skip_whitespace()

        if (num := self._get_num_helper()) == "":
            return None

        return int(num)

    def _get_num_helper(self) -> str:
        if self.not_done and REGEX_NUM.fullmatch(self.peak()):
            return self.next() + self._get_num_helper()

        return ""

    @add_exception_functionality
    def get_char(self, char: str, *, ex: Exception | None = None):
        self.skip_whitespace()

        if self.not_done and self.peak() == char:
            self._index += 1

            return True

        return False

    @add_exception_functionality
    def get_dash(self, *, ex: Exception | None = None):
        self.skip_whitespace()

        if self.is_done:
            return False

        index_before = self._index

        while self.not_done:
            match self.peak():
                case "-" | "\u2010" | "\u2011" | "\u2012" | "\u2013" | "\u2014" | "\u2015" | "\u2212" | "\u2E3A" | "\u2E3B":
                    self._index += 1
                case _:
                    break

        return index_before < self._index

    @add_exception_functionality
    def get_end(self, *, ex: Exception | None = None):
        self.skip_whitespace()

        return self.is_done

    @property
    def not_done(self):
        return self._index < len(self.str)

    @property
    def is_done(self):
        return not self.not_done
