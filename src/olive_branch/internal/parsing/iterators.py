import functools
from collections.abc import Sequence
from typing import Callable
from olive_branch.internal.parsing.regexes import REGEX_ALPHA_WHITESPACE_OR_DOT, REGEX_NUM, REGEX_WHITESPACE
from olive_branch.internal.parsing.tokens import BookToken, ChapterToken, RangeToken, Token, TokenList, VerseToken
from olive_branch.internal.verses import Verse, VerseRange, create_verse_or_range, get_verse_or_first_verse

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
    def expect_get_name(self, *, err: str) -> str:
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
    def expect_get_num(self, *, err: str) -> int:
        ...

    def try_get_char(self, char: str):
        self.skip_whitespace()

        if self.not_done and peak(self) == char:
            self._index += 1

            return True

        return False


    @OliveBranchIterator.create_expect_method_from(try_get_char)
    def expect_get_char(self, char: str, *, err: str) -> bool:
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
    def expect_get_dash(self, *, err: str) -> bool:
        ...

    def try_get_end(self):
        self.skip_whitespace()

        return self.is_done

    @OliveBranchIterator.create_expect_method_from(try_get_end)
    def expect_get_end(self, *, err: str) -> bool:
        ...

class TokenIterator(OliveBranchIterator[TokenList, Token]):
    @staticmethod
    def create_try_get_token_method[T: Token](return_type: type[T]):
        def factory(try_get_fn: Callable) -> Callable[[TokenIterator], T | None]:
            @functools.wraps(try_get_fn)
            def wrapper(self: TokenIterator):
                if self.is_done or peak(self) is None or not isinstance(peak(self), return_type):
                    return None

                return next(self)

            return wrapper # type: ignore

        return factory

    @staticmethod
    def create_try_get_range_token_method[T: BookToken | ChapterToken | VerseToken](
        range_type: type[T]
    ):
        def factory(try_get_fn: Callable) -> Callable[[TokenIterator], RangeToken | None]:
            @functools.wraps(try_get_fn)
            def wrapper(self: TokenIterator):
                if self.is_done:
                    return None

                current_token = peak(self)

                if current_token is None or not (
                    isinstance(current_token, RangeToken) and current_token.range_type is range_type
                ):
                    return None

                return next(self)

            return wrapper # type: ignore

        return factory

    @create_try_get_token_method(BookToken)
    def try_get_book(self) -> BookToken | None:
        ...

    @create_try_get_token_method(ChapterToken)
    def try_get_chapter(self) -> ChapterToken | None:
        ...

    @create_try_get_token_method(VerseToken)
    def try_get_verse(self) -> VerseToken | None:
        ...

    @create_try_get_range_token_method(BookToken)
    def try_get_book_range(self) -> RangeToken | None:
        ...

    @create_try_get_range_token_method(ChapterToken)
    def try_get_chapter_range(self) -> RangeToken | None:
        ...

    @create_try_get_range_token_method(VerseToken)
    def try_get_verse_range(self) -> RangeToken | None:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_book)
    def expect_get_book(self, *, err: str) -> BookToken:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_chapter)
    def expect_get_chapter(self, *, err: str) -> ChapterToken:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_verse)
    def expect_get_verse(self, *, err: str) -> VerseToken:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_book_range)
    def expect_get_book_range(self, *, err: str) -> RangeToken:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_chapter_range)
    def expect_get_chapter_range(self, *, err: str) -> RangeToken:
        ...

    @OliveBranchIterator.create_expect_method_from(try_get_verse_range)
    def expect_get_verse_range(self, *, err: str) -> RangeToken:
        ...

class VerseIterator(OliveBranchIterator[list[Verse | VerseRange], Verse | VerseRange]):
    def get_all_verses_in_book_or_chapter(self, *, split_by_book: bool):
        first_verse = get_verse_or_first_verse(peak(self))

        has_remainder = False

        while self.not_done:
            verse_or_range = peak(self)

            if isinstance(verse_or_range, Verse):
                verse = verse_or_range

                if verse.book != first_verse.book or (
                    not split_by_book and
                    verse.chapter != first_verse.chapter
                ):
                    break
            else:
                verse_range = verse_or_range

                if verse_range.last.book != first_verse.book:
                    has_remainder = verse_range.first.book == first_verse.book and (
                        split_by_book or
                        verse_range.first.chapter == first_verse.chapter
                    )

                    break
                if verse_range.first.book != first_verse.book:
                    break
                elif not split_by_book:
                    if verse_range.last.chapter != first_verse.chapter:
                        has_remainder = verse_range.first.chapter == first_verse.chapter

                        break
                    elif verse_range.first.chapter != first_verse.chapter:
                        break

            yield next(self)

        if has_remainder:
            yield self.split_current_range(split_by_book=split_by_book)

    def split_current_range(self, *, split_by_book: bool):
        if isinstance(verse_range := peak(self), Verse):
            raise Exception("Cannot split a `Verse`")

        first_book = verse_range.first.book
        first_chapter = verse_range.first.chapter

        for verse in verse_range:
            if verse.is_not_last_verse:
                if split_by_book:
                    if verse.next_verse.book > first_book:
                        break
                else:
                    if (
                        verse.next_verse.book > first_book or
                        verse.next_verse.chapter > first_chapter
                    ):
                        break
        else:
            err = "Entire `VerseRange` was contained within the same "
            err += "book" if split_by_book else "chapter"

            raise Exception(err)

        self._sequence = [
            # Verses and ranges prior
            *self._sequence[:self._index],

            # Split range
            create_verse_or_range(verse_range.first, verse),
            create_verse_or_range(verse.next_verse, verse_range.last),

            # Verses and ranges after
            *self._sequence[self._index + 1:]
        ]

        # Current index ends at the index of the second half of the range
        return next(self)
