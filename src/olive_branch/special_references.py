from olive_branch.internal.books import Book
from olive_branch.internal.parsing.parser import Parser
from olive_branch.internal.verses import Verse, get_verse_range_for_book, get_verse_range_for_chapter
from olive_branch.references import ScriptureReference

class BookReference(ScriptureReference):
    def __init__(self, ref: str):
        self._verses = [Parser.parse_book_only(ref)]

    @classmethod
    def create_from_book(cls, book: Book):
        instance = cls.__new__(cls)

        instance._verses = [get_verse_range_for_book(book)]

        return instance

class ChapterReference(ScriptureReference):
    def __init__(self, ref: str):
        self._verses = [Parser.parse_chapter_only(ref)]

    @property
    def book(self):
        return BookReference.create_from_book(self._verse_range.first.book)

    @property
    def chapter_num(self):
        return self._verse_range.first.chapter

    @property
    def _verse_range(self):
        return self._verses[0]

    @classmethod
    def create_from_chapter(cls, book: Book, chapter: int):
        instance = cls.__new__(cls)

        instance._verses = [get_verse_range_for_chapter(book, chapter)]

        return instance

class VerseReference(ScriptureReference):
    def __init__(self, ref: str):
        self._verses = [Parser.parse_verse_only(ref)]

    @property
    def book(self):
        return BookReference.create_from_book(self._verse.book)

    @property
    def chapter(self):
        return ChapterReference.create_from_chapter(self._verse.book, self._verse.chapter)

    @property
    def chapter_num(self):
        return self._verse.chapter

    @property
    def verse_num(self):
        return self._verse.verse_num

    @property
    def _verse(self):
        return self._verses[0]

    @classmethod
    def create_from_verse(cls, verse: Verse):
        instance = cls.__new__(cls)

        instance._verses = [verse]

        return instance
