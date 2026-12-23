from olive_branch.internal.parsing.iterators import StringIterator
from olive_branch.internal.parsing.tokens import BookToken, ChapterToken, TokenList, VerseToken

class Lexer:
    def __init__(self, string: str):
        self._it = StringIterator(string)
        self._tokens = TokenList()

    def _lex_book(self, name: str | None = None):
        if name is None:
            name = self._it.expect_get_name(err="Expected a book name")

        self._tokens.add_book(name)

        if self._it.try_get_end():
            ...
        elif self._it.try_get_char(";"):
            self._lex_book()
        elif self._it.try_get_dash():
            name = self._it.expect_get_name(err="Expected a book name")

            self._tokens.add_book(name)

            self._tokens.uproot_tokens_with_range(BookToken)
        else:
            num = self._it.expect_get_num(err="Expected a number, dash, simicolon, or string terminator")

            self._lex_chapter(num)

    def _lex_chapter(self, num: int | None = None):
        if num is None:
            num = self._it.expect_get_num(err="Expected a chapter number")

        self._tokens.add_chapter(num)

        if self._it.try_get_end():
            ...
        elif self._it.try_get_char(";"):
            self._lex_book_or_chapter()
        elif self._it.try_get_dash():
            self._lex_chapter_range()
        else:
            self._it.expect_get_char(":", err="Expected a dash, colon, simicolon, or string terminator")

            self._lex_verse()

    def _lex_verse(self, num: int | None = None):
        if num is None:
            num = self._it.expect_get_num(err="Expected a verse number")

        self._tokens.add_verse(num)

        if self._it.try_get_end():
            ...
        elif self._it.try_get_char(","):
            self._lex_verse()
        elif self._it.try_get_dash():
            self._lex_verse_range()
        else:
            self._it.expect_get_char(";", err="Expected a dash, comma, simicolon, or string terminator")

            self._lex_book_or_chapter()

    def _lex_book_or_end(self):
        if name := self._it.try_get_name():
            self._lex_book(name)
        else:
            self._it.expect_get_end(err="Expected a book name or string terminator")

    def _lex_book_or_chapter(self):
        if name := self._it.try_get_name():
            self._lex_book(name)
        else:
            num = self._it.expect_get_num(err="Expected a book name or chapter number")

            self._lex_chapter(num)

    def _lex_chapter_range(self):
        if name := self._it.try_get_name():
            self._tokens.add_book(name)

            num = self._it.expect_get_num(err="Expected a chapter number")

            self._tokens.add_chapter(num)

            uproot_type = BookToken
        else:
            num = self._it.expect_get_num(err="Expected a book name or chapter number")

            self._tokens.add_chapter(num)

            uproot_type = ChapterToken

        self._tokens.uproot_tokens_with_range(uproot_type)

        if self._it.try_get_end():
            return

        self._it.expect_get_char(";", err="Expected a simicolon")

        self._lex_book_or_chapter()

    def _lex_verse_range(self):
        if name := self._it.try_get_name():
            self._tokens.add_book(name)

            num = self._it.expect_get_num(err="Expected a chapter number")

            self._tokens.add_chapter(num)

            self._it.expect_get_char(":", err="Expected a colon")

            num = self._it.expect_get_num(err="Expected a verse number")

            self._tokens.add_verse(num)

            self._tokens.uproot_tokens_with_range(BookToken)

            if not self._it.try_get_end():
                self._it.expect_get_char(";", err="Expected a simicolon")

                self._lex_book()
        else:
            num = self._it.expect_get_num(err="Expected a book name, chapter number, or verse number")

            if self._it.try_get_char(":"):
                self._tokens.add_chapter(num)

                num = self._it.expect_get_num(err="Expected a verse number")

                self._tokens.add_verse(num)

                self._tokens.uproot_tokens_with_range(ChapterToken)

                if not self._it.try_get_end():
                    self._it.expect_get_char(";", err="Expected a simicolon")

                    self._lex_book_or_chapter()
            else:
                self._tokens.add_verse(num)

                self._tokens.uproot_tokens_with_range(VerseToken)

                if self._it.try_get_end():
                    ...
                elif self._it.try_get_char(","):
                    self._lex_verse()
                else:
                    self._it.expect_get_char(";", err="Expected a comma, simicolon, or string terminator")

                    self._lex_book_or_chapter()

    @staticmethod
    def lex(ref: str):
        lexer = Lexer(ref)

        lexer._lex_book_or_end()

        return lexer._tokens
