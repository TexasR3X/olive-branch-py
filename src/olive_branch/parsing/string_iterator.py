from olive_branch.parsing.regexes import REGEX_ALPHA_OR_NUM, REGEX_ALPHA_OR_WHITESPACE, REGEX_WHITESPACE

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

    def get_next_name(self) -> str:
        self.skip_whitespace()

        if self.not_done and REGEX_ALPHA_OR_NUM.fullmatch(self.peak()):
            return self.next() + self._get_next_name__helper()

        return ""
    def _get_next_name__helper(self) -> str:
        if self.not_done and REGEX_ALPHA_OR_WHITESPACE.fullmatch(self.peak()):
            return self.next() + self._get_next_name__helper()

        return ""

    @property
    def not_done(self):
        return self._index + 1 < len(self.str)

    @property
    def is_done(self):
        return not self.not_done
