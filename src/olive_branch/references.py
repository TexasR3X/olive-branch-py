from olive_branch.internal.books import Book, get_book_from_str
from olive_branch.internal.parsing.iterators import VerseIterator
from olive_branch.internal.parsing.parser import Parser
from olive_branch.internal.utils import create_get_fn_from_try_get_fn
from olive_branch.internal.verses import Verse, VerseRange, get_verse_or_first_verse, get_verse_or_last_verse, get_verse_range_for_book, get_verse_range_for_chapter

class ScriptureReference:
    """
    Container for storing and working with a scripture reference.
    """

    def __init__(self, *refs: str):
        merged_ref = ";".join(refs)

        self._verses = Parser.parse(merged_ref)

        self._organize_verses()

    def __eq__(self, other: object):
        return isinstance(other, ScriptureReference) and self._verses == other._verses

    def __str__(self):
        return self.get_as_str()

    def __repr__(self):
        return f"ScriptureReference({self})"

    def __add__(self, other: ScriptureReference | str):
        return self.join(other)

    # TODO: Update this function to actually format the reference properly
    # TODO: Add config parameters
    def get_as_str(self):
        return str(self._verses)

    def try_get_as_book(self):
        if len(self._verses) == 1 and self._verses[0] == get_verse_range_for_book(
            book := self.first_verse.book._book
        ):
            return BookReference.create_from_book(book)

        return None

    @create_get_fn_from_try_get_fn(
        try_get_as_book,
        Exception("Reference is not contained within a book")
    )
    def get_as_book(self) -> BookReference:
        ...

    def try_get_as_chapter(self):
        if len(self._verses) == 1 and self._verses[0] == get_verse_range_for_chapter(
            book := self.first_verse.book._book,
            chapter := self.first_verse.chapter.chapter_num
        ):
            return ChapterReference.create_from_chapter(book, chapter)

        return None

    @create_get_fn_from_try_get_fn(
        try_get_as_chapter,
        Exception("Reference is not contained within a chapter")
    )
    def get_as_chapter(self) -> ChapterReference:
        ...

    def try_get_as_verse(self):
        if len(self._verses) == 1 and isinstance(verse := self._verses[0], Verse):
            return VerseReference.create_from_verse(verse)

        return None

    @create_get_fn_from_try_get_fn(
        try_get_as_verse,
        Exception("Reference contains more than just one verse")
    )
    def get_as_verse(self) -> VerseReference:
        ...

    def get_as_verses_and_ranges(self):
        for verse_or_range in self._verses:
            if isinstance(verse_or_range, Verse):
                yield VerseReference.create_from_verse(verse_or_range)
            else:
                yield ScriptureReference.create_from_verses([verse_or_range])

    def get_books_in_ref(self):
        for ref in self.split_by_book():
            yield ref.first_verse.book

    def join(self, other: ScriptureReference | str):
        if isinstance(other, str):
            other = ScriptureReference(other)

        return ScriptureReference.create_from_verses([*self._verses, *other._verses])

    def split_by_book(self):
        return self.split_by_book_or_chapter(split_by_book=True)

    def split_by_chapter(self):
        return self.split_by_book_or_chapter(split_by_book=False)

    def split_by_verse(self):
        for verse_or_range in self._verses:
            if isinstance(verse_or_range, Verse):
                yield VerseReference.create_from_verse(verse_or_range)
            else:
                for verse in verse_or_range:
                    yield VerseReference.create_from_verse(verse)

    def split_by_book_or_chapter(self, *, split_by_book: bool):
        it = VerseIterator(self._verses)

        while it.not_done:
            verses = list(it.get_all_verses_in_book_or_chapter(split_by_book=split_by_book))

            yield ScriptureReference.create_from_verses(verses)

    def is_in_book(self, book: BookReference | str):
        if isinstance(book, str):
            book = BookReference(book)

        split_refs = self.split_by_book()

        first_ref = next(split_refs)
        second_ref = next(split_refs, None)

        return second_ref is None and first_ref == book

    def is_not_in_book(self, book: BookReference | str):
        return not self.is_in_book(book)

    def is_in_chapter(self, chapter: ChapterReference | str):
        if isinstance(chapter, str):
            chapter = ChapterReference(chapter)

        split_refs = self.split_by_chapter()

        first_ref = next(split_refs)
        second_ref = next(split_refs, None)

        return second_ref is None and first_ref == chapter

    def is_not_in_chapter(self, chapter: ChapterReference | str):
        return not self.is_in_chapter(chapter)

    def _organize_verses(self):
        if len(self._verses) == 0:
            return

        self._verses.sort(key=lambda verse_or_range: (
            verse_or_range.first if isinstance(verse_or_range, VerseRange) else verse_or_range
        ))

        organized_verses = [self._verses.pop(0)]

        for unorganized_verse_or_range in self._verses:
            organized_verse_or_range = organized_verses[-1]

            if isinstance(organized_verse_or_range, Verse):
                organized_verse = organized_verse_or_range

                # Handle organized `Verse` and unorganized `Verse`
                if isinstance(unorganized_verse_or_range, Verse):
                    unorganized_verse = unorganized_verse_or_range

                    if organized_verse == unorganized_verse:
                        ...
                    elif organized_verse.next_verse == unorganized_verse:
                        organized_verses[-1] = VerseRange(organized_verse, unorganized_verse)
                    else:
                        organized_verses.append(unorganized_verse)
                # Handle organized `Verse` and unorganized `VerseRange`
                else:
                    unorganized_range = unorganized_verse_or_range

                    if organized_verse in unorganized_range:
                        organized_verses[-1] = unorganized_range
                    elif organized_verse.next_verse in unorganized_range:
                        organized_verses[-1] = VerseRange(organized_verse, unorganized_range.last)
                    else:
                        organized_verses.append(unorganized_range)
            else:
                organized_range = organized_verse_or_range

                # Handle organized `VerseRange` and unorganized `Verse`
                if isinstance(unorganized_verse_or_range, Verse):
                    unorganized_verse = unorganized_verse_or_range

                    if unorganized_verse in organized_range:
                        ...
                    elif organized_range.last.next_verse == unorganized_verse:
                        organized_verses[-1] = VerseRange(organized_range.first, unorganized_verse)
                    else:
                        organized_verses.append(unorganized_verse)
                # Handle organized `VerseRange` and unorganized `VerseRange`
                else:
                    unorganized_range = unorganized_verse_or_range
            
                    if organized_range.last.next_verse == unorganized_range.first:
                        organized_verses[-1] = VerseRange(organized_range.first, unorganized_range.last)
                    elif organized_range in unorganized_range:
                        organized_verses[-1] = unorganized_range
                    elif unorganized_range in organized_range:
                        organized_verses[-1] = organized_range
                    elif organized_range.overlaps(unorganized_range):
                        organized_verses[-1] = organized_range | unorganized_range
                    else:
                        organized_verses.append(unorganized_range)

        self._verses = organized_verses

    # TODO: Add error handling for empty `ScriptureReference`s
    @property
    def first_verse(self):
        return VerseReference.create_from_verse(
            get_verse_or_first_verse(self._verses[0])
        )

    # TODO: Add error handling for empty `ScriptureReference`s
    @property
    def last_verse(self):
        return VerseReference.create_from_verse(
            get_verse_or_last_verse(self._verses[-1])
        )

    @property
    def is_range(self):
        return len(self._verses) == 1 and isinstance(self._verses[0], VerseRange)

    @classmethod
    def create_from_verses(
        cls,
        verses: list[Verse | VerseRange],
        *,
        assume_verses_are_sorted = False,
        copy_verses = False
    ):
        instance = cls.__new__(cls)
        
        if copy_verses:
            instance._verses = [verse_or_range.copy() for verse_or_range in verses]
        else:
            instance._verses = verses

        if not assume_verses_are_sorted:
            instance._organize_verses()

        return instance

class BookReference(ScriptureReference):
    def __init__(self, ref: str):
        self._verses = [Parser.parse_book_only(ref)]

    @property
    def _book(self):
        return self._verse_range.first.book

    @property
    def _verse_range(self):
        return self._verses[0]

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
    def _book(self):
        return self._verse_range.first.book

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
