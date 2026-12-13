from collections.abc import Sequence
import functools
from typing import Callable
from olive_branch.parsing.regexes import REGEX_ALPHA_WHITESPACE_OR_DOT, REGEX_NUM, REGEX_WHITESPACE
from olive_branch.parsing.tokens import BookToken, ChapterToken, RangeToken, Token, TokenList, VerseToken

def peak[S: Sequence, E](it: OliveBranchIterator[S, E]) -> E:
    return it._sequence[it._index] 

class OliveBranchIterator[SequenceType: Sequence, ElementType]:
    def __init__(self, sequence: SequenceType):
        self._sequence = sequence
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self) -> ElementType:
        cur_item = peak(self)

        self._index += 1

        return cur_item

    @property
    def not_done(self):
        return self._index < len(self._sequence)

    @property
    def is_done(self):
        return not self.not_done

    @staticmethod
    def create_expect_method_from(try_fn: Callable):
        def factory[**P, R](expect_fn: Callable[P, R]) -> Callable[P, R]:
            @functools.wraps(expect_fn)
            def wrapper(*args, **kwargs):
                err: str | None = kwargs.pop("err", None)

                if (result := try_fn(*args, **kwargs)) or err is None:
                        return result

                raise Exception(err)

            return wrapper

        return factory

class StringIterator(OliveBranchIterator[str, str]):
    def skip_whitespace(self):
        while self.not_done and REGEX_WHITESPACE.fullmatch(peak(self)):
            self._index += 1

    def try_get_name(self):
        self.skip_whitespace()

        index_before = self._index

        num_prefix = self._try_get_num_helper()

        self.skip_whitespace()

        if rest_of_name := self._try_get_name_helper():
            return num_prefix + rest_of_name

        self._index = index_before

        return None

    def _try_get_name_helper(self) -> str:
        if self.not_done and REGEX_ALPHA_WHITESPACE_OR_DOT.fullmatch(peak(self)):
            return next(self) + self._try_get_name_helper()

        return ""

    @OliveBranchIterator.create_expect_method_from(try_get_name)
    def expect_get_name(self, *, err: str | None = None) -> str:
        ...

    def try_get_num(self):
        self.skip_whitespace()

        if (num := self._try_get_num_helper()) == "":
            return None

        return int(num)

    def _try_get_num_helper(self) -> str:
        if self.not_done and REGEX_NUM.fullmatch(peak(self)):
            return next(self) + self._try_get_num_helper()

        return ""

    @OliveBranchIterator.create_expect_method_from(try_get_num)
    def expect_get_num(self, *, err: str | None = None) -> int:
        ...

    def try_get_char(self, char: str):
        self.skip_whitespace()

        if self.not_done and peak(self) == char:
            self._index += 1

            return True

        return False


    @OliveBranchIterator.create_expect_method_from(try_get_char)
    def expect_get_char(self, char: str, *, err: str | None = None) -> bool:
        ...

    def try_get_dash(self):
        self.skip_whitespace()

        if self.is_done:
            return False

        index_before = self._index

        while self.not_done:
            match peak(self):
                case "-" | "\u2010" | "\u2011" | "\u2012" | "\u2013" | "\u2014" | "\u2015" | "\u2212" | "\u2E3A" | "\u2E3B":
                    self._index += 1
                case _:
                    break

        return index_before < self._index

    @OliveBranchIterator.create_expect_method_from(try_get_dash)
    def expect_get_dash(self, *, err: str | None = None) -> bool:
        ...

    def try_get_end(self):
        self.skip_whitespace()

        return self.is_done

    @OliveBranchIterator.create_expect_method_from(try_get_end)
    def expect_get_end(self, *, err: str | None = None) -> bool:
        ...

class TokenIterator(OliveBranchIterator[TokenList, Token]):
    @staticmethod
    def create_try_get_token_method[**P, R](try_get_fn: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(try_get_fn)
        def wrapper(self):
            if peak(self) is None:
                return None

            return next(self) if isinstance(peak(self), type(R)) else None

        return wrapper # type: ignore

    @create_try_get_token_method
    def try_get_book(self) -> BookToken | None:
        ...

    @create_try_get_token_method
    def try_get_chapter(self) -> ChapterToken | None:
        ...

    @create_try_get_token_method
    def try_get_verse(self) -> VerseToken | None:
        ...

    @create_try_get_token_method
    def try_get_range(self) -> RangeToken | None:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_book)
    def expect_get_book(self, *, err: str | None = None) -> BookToken | None:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_chapter)
    def expect_get_chapter(self, *, err: str | None = None) -> ChapterToken | None:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_verse)
    def expect_get_verse(self, *, err: str | None = None) -> VerseToken | None:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_range)
    def expect_get_range(self, *, err: str | None = None) -> RangeToken | None:
        ...
