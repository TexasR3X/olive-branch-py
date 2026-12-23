from olive_branch.internal.books import Book, get_book_from_str
from olive_branch.internal.parsing.iterators import StringIterator, TokenIterator
from olive_branch.internal.parsing.lexer import Lexer
from olive_branch.internal.parsing.tokens import BookToken, ChapterToken, TokenList, VerseToken
from olive_branch.internal.verses import Verse, VerseRange, get_verse_range_for_book, get_verse_range_for_chapter

class Parser:
    def __init__(self, tokens: TokenList):
        self._it = TokenIterator(tokens)
        self._current_book: Book | None = None
        self._current_chapter: int | None = None
        self._verses: list[Verse | VerseRange] = []

    def _parse_book_or_book_range(self, *, err: str = "Expected a book, book range, or end"):
        self._current_book = None
        self._current_chapter = None

        if self._it.is_done:
            ...
        elif book_token := self._it.try_get_book():
            self._parse_book(book_token)
        else:
            self._it.expect_get_book_range(err=err)

            self._parse_book_range()

    def _parse_book(self, book_token: BookToken):
        if book_token is None:
            book_token = self._it.expect_get_book(err="Expected a book")

        self._current_book = book_token.get_book()

        if chapter_token := self._it.try_get_chapter():
            self._parse_chapter(chapter_token)
        elif self._it.try_get_chapter_range():
            self._parse_chapter_range()
        else:
            self._add_verse_range_instance()

            self._parse_book_or_book_range()

    def _parse_chapter(self, chapter_token: ChapterToken | None = None):
        if chapter_token is None:
            chapter_token = self._it.expect_get_chapter(err="Expected a chapter")

        self._current_chapter = chapter_token.get_num()

        if verse_token := self._it.try_get_verse():
            self._parse_verse(verse_token)
        elif self._it.try_get_verse_range():
            self._parse_verse_range()
        else:
            self._add_verse_range_instance(chapter_tokens=(chapter_token, chapter_token))

            if chapter_token := self._it.try_get_chapter():
                self._parse_chapter(chapter_token)
            elif self._it.try_get_chapter_range():
                self._parse_chapter_range()
            else:
                self._parse_book_or_book_range()

    def _parse_verse(self, verse_token: VerseToken | None = None):
        if verse_token is None:
            verse_token = self._it.expect_get_verse(err="Expected a verse")

        self._add_verse_instance(verse_token)

        if verse_token := self._it.try_get_verse():
            self._parse_verse(verse_token)
        elif self._it.try_get_verse_range():
            self._parse_verse_range()
        elif chapter_token := self._it.try_get_chapter():
            self._parse_chapter(chapter_token)
        elif self._it.try_get_chapter_range():
            self._parse_chapter_range()
        else:
            self._parse_book_or_book_range(
                err="Expected a book, book range, chapter, chapter range, verse, verse range, or end"
            )

    def _parse_book_range(self):
        book_token_1 = self._it.expect_get_book(err="Expected a book")

        if chapter_token_1 := self._it.try_get_chapter():
            if verse_token_1 := self._it.try_get_verse():
                book_token_2 = self._it.expect_get_book(err="Expected a book")

                chapter_token_2 = self._it.expect_get_chapter(err="Expected a chapter")

                verse_token_2 = self._it.expect_get_verse(err="Expected a verse")

                self._add_verse_range_instance(
                    book_tokens=(book_token_1, book_token_2),
                    chapter_tokens=(chapter_token_1, chapter_token_2),
                    verse_tokens=(verse_token_1, verse_token_2)
                )
            else:
                book_token_2 = self._it.expect_get_book(err="Expected a book or verse")

                chapter_token_2 = self._it.expect_get_chapter(err="Expected a chapter")

                self._add_verse_range_instance(
                    book_tokens=(book_token_1, book_token_2),
                    chapter_tokens=(chapter_token_1, chapter_token_2)
                )
        else:
            book_token_2 = self._it.expect_get_book(err="Expected a book or chapter")

            self._add_verse_range_instance(book_tokens=(book_token_1, book_token_2))
        
        self._parse_book_or_book_range()

    def _parse_chapter_range(self):
        self._current_chapter = None

        chapter_token_1 = self._it.expect_get_chapter(err="Expected a chapter")

        if verse_token_1 := self._it.try_get_verse():
            chapter_token_2 = self._it.expect_get_chapter(err="Expected a chapter")

            verse_token_2 = self._it.expect_get_verse(err="Expected a verse")

            self._add_verse_range_instance(
                chapter_tokens=(chapter_token_1, chapter_token_2),
                verse_tokens=(verse_token_1, verse_token_2)
            )
        else:
            chapter_token_2 = self._it.expect_get_chapter(err="Expected a chapter")

            self._add_verse_range_instance(chapter_tokens=(chapter_token_1, chapter_token_2))

        if chapter_token := self._it.try_get_chapter():
            self._parse_chapter(chapter_token)
        elif self._it.try_get_chapter_range():
            self._parse_chapter_range()
        else:
            self._parse_book_or_book_range(err="Expected a book, book range, chapter, chapter range, or end")

    def _parse_verse_range(self):
        verse_token_1 = self._it.expect_get_verse(err="Expected a verse")

        verse_token_2 = self._it.expect_get_verse(err="Expected a verse")

        self._add_verse_range_instance(verse_tokens=(verse_token_1, verse_token_2))

        if verse_token := self._it.try_get_verse():
            self._parse_verse(verse_token)
        elif self._it.try_get_verse_range():
            self._parse_verse_range()
        elif chapter_token := self._it.try_get_chapter():
            self._parse_chapter(chapter_token)
        elif self._it.try_get_chapter_range():
            self._parse_chapter_range()
        else:
            self._parse_book_or_book_range(
                err="Expected a book, book range, chapter, chapter range, verse, verse range, or end"
            )

    def _add_verse_range_instance(
        self,
        *,
        book_tokens: tuple[BookToken, BookToken] | None = None,
        chapter_tokens: tuple[ChapterToken, ChapterToken] | None = None,
        verse_tokens: tuple[VerseToken, VerseToken] | None = None
    ):
        if book_tokens and not chapter_tokens and verse_tokens:
            raise Exception("`chapter_tokens` cannot be the only missing argument")

        # Get the first and second book
        if book_tokens is None:
            if self._current_book is None:
                raise Exception("There is no `current_book`")

            book_1 = self._current_book
            book_2 = self._current_book
        else:
            book_1 = book_tokens[0].get_book()
            book_2 = book_tokens[1].get_book()

        # Get the first and second chapter numbers
        if chapter_tokens is None:
            if self._current_chapter is None:
                if verse_tokens is None:
                    chapter_1 = 1
                    chapter_2 = book_2.chapter_count
                else:
                    raise Exception("If `current_chapter` is `None`, then `verse_tokens` must also be `None`")
            else:
                chapter_1 = self._current_chapter
                chapter_2 = self._current_chapter
        else:
            chapter_1 = chapter_tokens[0].get_num()
            chapter_2 = chapter_tokens[1].get_num()

        # Get the first and second verse numbers
        if verse_tokens is None:
            verse_num_1 = 1
            verse_num_2 = book_2.chapter_lens[chapter_2]
        else:
            verse_num_1 = verse_tokens[0].get_num()
            verse_num_2 = verse_tokens[1].get_num()

        # Create the `VerseRange`, and add it to `verses`
        first_verse = Verse(book_1, chapter_1, verse_num_1)
        last_verse = Verse(book_2, chapter_2, verse_num_2)

        verse_range = VerseRange(first_verse, last_verse)

        self._verses.append(verse_range)

    def _add_verse_instance(self, verse_token: VerseToken):
        if not self._current_book or not self._current_chapter:
            raise Exception("`current_book` and `current_chapter` must not be `None`")

        verse = Verse(
            self._current_book,
            self._current_chapter,
            verse_token.get_num()
        )

        self._verses.append(verse)

    @staticmethod
    def _parse_tokens(tokens: TokenList):
        parser = Parser(tokens)
        
        parser._parse_book_or_book_range()

        return parser._verses

    @staticmethod
    def parse(ref: str):
        tokens = Lexer.lex(ref)

        return Parser._parse_tokens(tokens)

    @staticmethod
    def parse_book_only(ref: str):
        it = StringIterator(ref)

        book = get_book_from_str(
            it.expect_get_name(err="Expected a book name")
        )

        it.expect_get_end(err="Expected a string terminator")

        return get_verse_range_for_book(book)

    @staticmethod
    def parse_chapter_only(ref: str):
        it = StringIterator(ref)

        book = get_book_from_str(
            it.expect_get_name(err="Expected a book name")
        )

        chapter = it.expect_get_num(err="Expected a chapter number")

        it.expect_get_end(err="Expected a string terminator")

        return get_verse_range_for_chapter(book, chapter)

    @staticmethod
    def parse_verse_only(ref: str):
        it = StringIterator(ref)

        book = get_book_from_str(
            it.expect_get_name(err="Expected a book name")
        )

        chapter = it.expect_get_num(err="Expected a chapter number")

        it.expect_get_char(":", err="Expected a colon")

        verse_num = it.expect_get_num(err="Expected a verse number")

        it.expect_get_end(err="Expected a string terminator")

        return Verse(book, chapter, verse_num)
