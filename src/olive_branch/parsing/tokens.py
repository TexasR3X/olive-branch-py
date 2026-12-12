from collections.abc import Sequence
from typing import overload
from olive_branch.books import Book, get_book_from_str

class Token:
    def get_book(self) -> Book:
        raise Exception("`Token` isn't a `BookToken`")

    def get_num(self) -> int:
        raise Exception("`Token` isn't a `ChapterToken` or `VerseToken`")

class BookToken(Token):
    def __init__(self, name: str):
        self.book = get_book_from_str(name)

    def __eq__(self, other: object):
        return isinstance(other, BookToken) and self.book == other.book

    def __repr__(self):
        return f"BookToken({(self.book)})"

    def get_book(self):
        return self.book

class ChapterToken(Token):
    def __init__(self, num: int):
        self.num = num

    def __eq__(self, other: object):
        return isinstance(other, ChapterToken) and self.num == other.num

    def __repr__(self):
        return f"ChapterToken({(self.num)})"

    def get_num(self):
        return self.num

class VerseToken(Token):
    def __init__(self, num: int):
        self.num = num

    def __eq__(self, other: object):
        return isinstance(other, VerseToken) and self.num == other.num

    def __repr__(self):
        return f"VerseToken({(self.num)})"

    def get_num(self):
        return self.num

class RangeToken(Token):
    def __init__(self, range_type: type[BookToken] | type[ChapterToken] | type[VerseToken]):
        self.range_type = range_type

    def __eq__(self, other: object):
        return isinstance(other, RangeToken) and self.range_type == other.range_type

    def __repr__(self):
        return f"RangeToken({(self.range_type.__name__)})"

class TokenList(Sequence[Token]):
    def __init__(self):
        self._tokens: list[Token] = []

    def __eq__(self, other: object):
        return isinstance(other, TokenList) and self._tokens == other._tokens

    def __repr__(self):
        return f"TokenList{self._tokens}"

    def __len__(self):
        return len(self._tokens)

    @overload
    def __getitem__(self, index: int) -> Token:
        ...

    @overload
    def __getitem__(self, index: slice) -> list[Token]:
        ...

    def __getitem__(self, index: int | slice):
        return self._tokens[index]

    def add_book(self, name: str | None):
        if name is None:
            raise Exception("Cannot pass `None` into `TokenList.add_book()`")

        self._tokens.append(BookToken(name))

    def add_chapter(self, num: int | None):
        if num is None:
            raise Exception("Cannot pass `None` into `TokenList.add_chapter()`")

        self._tokens.append(ChapterToken(num))

    def add_verse(self, num: int | None):
        if num is None:
            raise Exception("Cannot pass `None` into `TokenList.add_verse()`")

        self._tokens.append(VerseToken(num))

    def uproot_tokens_with_range(self, type_to_uproot: type[BookToken] | type[ChapterToken] | type[VerseToken]):
        i = len(self)

        for _ in (0, 1):
            while i > 0:
                i -= 1

                if isinstance(self[i], type_to_uproot):
                    break
            else:
                raise Exception("Failed to insert range")

        self._tokens.insert(i, RangeToken(type_to_uproot))

    @staticmethod
    def create_from_list(tokens: list[Token]):
        token_list = TokenList()

        token_list._tokens = tokens

        return token_list
