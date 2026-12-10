from olive_branch.parsing.string_iterator import StringIterator
from olive_branch.parsing.tokens import BookToken, ChapterToken, TokenList, VerseToken

class Lexer:
    def __init__(self, string: str):
        self.it = StringIterator(string)
        self._tokens = TokenList()

    def lex(self):
        self._lex_book()

        return self._tokens

    def _lex_book(self, name: str | None = None):
        if name is None:
            name = self.it.get_name(ex=Exception("Expected a book name"))

        self._tokens.add_book(name)

        if self.it.get_end():
            pass
        elif self.it.get_char(";"):
            self._lex_book()
        elif self.it.get_dash():
            name = self.it.get_name(ex=Exception("Expected a book name"))

            self._tokens.add_book(name)

            self._tokens.uproot_tokens_with_range(BookToken)
        else:
            num = self.it.get_num(ex=Exception("Expected a number, dash, simicolon, or string terminator"))

            self._lex_chapter(num)

    def _lex_chapter(self, num: int | None = None):
        if num is None:
            num = self.it.get_num(ex=Exception("Expected a chapter number"))

        self._tokens.add_chapter(num)

        if self.it.get_end():
            pass
        elif self.it.get_char(";"):
            self._lex_book_or_chapter()
        elif self.it.get_dash():
            self._lex_chapter_range()
        else:
            self.it.get_char(":", ex=Exception("Expected a dash, colon, simicolon, or string terminator"))

            self._lex_verse()

    def _lex_verse(self, num: int | None = None):
        if num is None:
            num = self.it.get_num(ex=Exception("Expected a verse number"))

        self._tokens.add_verse(num)

        if self.it.get_end():
            pass
        elif self.it.get_char(","):
            self._lex_verse()
        elif self.it.get_dash():
            self._lex_verse_range()
        else:
            self.it.get_char(";", ex=Exception("Expected a dash, comma, simicolon, or string terminator"))

            self._lex_book_or_chapter()

    def _lex_book_or_chapter(self):
        if name := self.it.get_name():
            self._lex_book(name)
        else:
            num = self.it.get_num(ex=Exception("Expected a book name or chapter number"))

            self._lex_chapter(num)

    def _lex_chapter_range(self):
        if name := self.it.get_name():
            self._tokens.add_book(name)

            num = self.it.get_num(ex=Exception("Expected a chapter number"))

            self._tokens.add_chapter(num)

            uproot_type = BookToken
        else:
            num = self.it.get_num(ex=Exception("Expected a book name or chapter number"))

            self._tokens.add_chapter(num)

            uproot_type = ChapterToken

        self._tokens.uproot_tokens_with_range(uproot_type)

        if self.it.get_end():
            return

        self.it.get_char(";", ex=Exception("Expected a simicolon"))

        self._lex_book_or_chapter()

    def _lex_verse_range(self):
        if name := self.it.get_name():
            self._tokens.add_book(name)

            num = self.it.get_num(ex=Exception("Expected a chapter number"))

            self._tokens.add_chapter(num)

            self.it.get_char(":", ex=Exception("Expected a colon"))

            num = self.it.get_num(ex=Exception("Expected a verse number"))

            self._tokens.add_verse(num)

            self._tokens.uproot_tokens_with_range(BookToken)

            if not self.it.get_end():
                self.it.get_char(";", ex=Exception("Expected a simicolon"))

                self._lex_book()
        else:
            num = self.it.get_num(ex=Exception("Expected a book name, chapter number, or verse number"))

            if self.it.get_char(":"):
                self._tokens.add_chapter(num)

                num = self.it.get_num(ex=Exception("Expected a verse number"))

                self._tokens.add_verse(num)

                self._tokens.uproot_tokens_with_range(ChapterToken)

                if not self.it.get_end():
                    self.it.get_char(";", ex=Exception("Expected a simicolon"))

                    self._lex_book_or_chapter()
            else:
                self._tokens.add_verse(num)

                self._tokens.uproot_tokens_with_range(VerseToken)

                if self.it.get_end():
                    pass
                elif self.it.get_char(","):
                    self._lex_verse()
                else:
                    self.it.get_char(";", ex=Exception("Expected a comma, simicolon, or string terminator"))

                    self._lex_book_or_chapter()

def parse(string: str):
    return Lexer(string).lex()
