from olive_branch.internal.books import Book, MORONI

class Verse:
    """
    Verse of scripture.

    Attributes:
        book (Book): The book in which the verse is located.
        chapter (int): The chapter in which the verse is located.
        verse_num (int): The verse's number within the chapter.
    """

    def __init__(self, book: Book, chapter: int, verse_num: int):
        if (
            chapter < 1 or
            book.chapter_count < chapter or
            verse_num < 1 or
            book.chapter_lens[chapter] < verse_num
        ):
            raise Exception("This verse doesn't exist.")

        self.book = book
        self.chapter = chapter
        self.verse_num = verse_num

    def __eq__(self, other: object):
        return isinstance(other, Verse) and (
            self.book == other.book and
            self.chapter == other.chapter and
            self.verse_num == other.verse_num
        )

    def __lt__(self, other: Verse):
        return (
            self.book < other.book or (
                self.book == other.book and (
                    self.chapter < other.chapter or (
                        self.chapter == other.chapter and
                        self.verse_num < other.verse_num
                    )
                )
            )
        )

    def __le__(self, other: Verse):
        return self == other or self < other

    def __gt__(self, other: Verse):
        return (
            self.book > other.book or (
                self.book == other.book and (
                    self.chapter > other.chapter or (
                        self.chapter == other.chapter and
                        self.verse_num > other.verse_num
                    )
                )
            )
        )

    def __ge__(self, other: Verse):
        return self == other or self > other

    def __str__(self):
        return f"{self.book} {self.chapter}:{self.verse_num}"

    def __repr__(self):
        return f"Verse({self.book} {self.chapter}:{self.verse_num})"

    def copy(self):
        return Verse(self.book, self.chapter, self.verse_num)

    def is_in_chapter(self, book: Book, chapter: int):
        return self.book == book and self.chapter == chapter

    def is_not_in_chapter(self, book: Book, chapter: int):
        return self.book != book or self.chapter != chapter

    def is_in_book(self, book: Book):
        return self.book == book

    def is_not_in_book(self, book: Book):
        return self.book != book

    @property
    def next_verse(self):
        """
        Getter that gets the next verse.

        Raises:
            IndexError: When called by the last verse in the last book.
        """

        if self.verse_num < self.book.chapter_lens[self.chapter]:
            return Verse(self.book, self.chapter, self.verse_num + 1)

        if self.chapter < self.book.chapter_count:
            return Verse(self.book, self.chapter + 1, 1)

        return Verse(self.book.next_book, 1, 1)

    @property
    def is_last_verse(self):
        return self == Verse(MORONI, 10, 34)

    @property
    def is_not_last_verse(self):
        return self != Verse(MORONI, 10, 34)

class VerseRange:
    """
    Range of scripture verses.

    Attributes:
        first (Verse): The first verse in the range.
        last (Verse): The last verse in the range.
    """

    def __init__(self, first: Verse, last: Verse):
        if first >= last:
            raise Exception("The first `Verse` in a `VerseRange` must come before the last `Verse`.")

        self.first = first
        self.last = last

    def __eq__(self, other: object):
        return isinstance(other, VerseRange) and (
            self.first == other.first and self.last == other.last
        )

    def __iter__(self):
        current_verse = self.first

        while True:
            yield current_verse

            if current_verse == self.last:
                break

            current_verse = current_verse.next_verse

    def __contains__(self, item: object):
        if isinstance(item, Verse):
            return self.first <= item <= self.last

        if isinstance(item, VerseRange):
            return self.first <= item.first and item.last <= self.last

        return False

    def __and__(self, other: VerseRange):
        if not self.overlaps(other):
            raise Exception("`VerseRange`s must overlap.")

        first = max(self.first, other.first)
        last = min(self.last, other.last)

        if first == last:
            return first

        return VerseRange(first, last)

    def __or__(self, other: VerseRange):
        if not self.overlaps(other):
            raise Exception("`VerseRange`s must overlap.")

        first = min(self.first, other.first)
        last = max(self.last, other.last)

        return VerseRange(first, last)

    def __str__(self):
        return f"{self.first}-{self.last}"

    def __repr__(self):
        return f"VerseRange({self})"

    def copy(self):
        return VerseRange(self.first, self.last)

    def overlaps(self, other: VerseRange):
        return (
            (other.first <= self.last and self.first <= other.last) or
            (self.first <= other.last and other.first <= self.last) or
            other in self or
            self in other
        )

    def is_in_chapter(self, book: Book, chapter: int):
        return self.is_in_book(book) and (
            self.first.chapter == chapter == self.last.chapter
        )

    def is_not_in_chapter(self, book: Book, chapter: int):
        return self.is_not_in_book(book) or (
            self.first.chapter != chapter != self.last.chapter
        )

    def is_in_book(self, book: Book):
        return self.first.book == book == self.last.book

    def is_not_in_book(self, book: Book):
        return self.first.book != book != self.last.book

def create_verse_or_range(first: Verse, last: Verse):
    return first if first == last else VerseRange(first, last)

def get_verse_or_first_verse(verse_or_range: Verse | VerseRange):
    return verse_or_range if isinstance(verse_or_range, Verse) else verse_or_range.first

def get_verse_or_last_verse(verse_or_range: Verse | VerseRange):
    return verse_or_range if isinstance(verse_or_range, Verse) else verse_or_range.last

def get_verse_range_for_book(book: Book):
    return VerseRange(
        Verse(book, 1, 1),
        Verse(book, book.chapter_count, book.chapter_lens[-1])
    )

def get_verse_range_for_chapter(book: Book, chapter: int):
    return VerseRange(
        Verse(book, chapter, 1),
        Verse(book, chapter, book.chapter_lens[chapter])
    )
