from olive_branch import Book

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

    def copy(self):
        return Verse(self.book, self.chapter, self.verse_num)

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

    def copy(self):
        return VerseRange(self.first, self.last)

    def __eq__(self, other: object):
        return isinstance(other, VerseRange) and (
            self.first == other.first and self.last == other.last
        )

    def __contains__(self, verse_or_range: object):
        if isinstance(verse_or_range, Verse):
            return self.first <= verse_or_range <= self.last

        if isinstance(verse_or_range, VerseRange):
            return self.first <= verse_or_range.first and verse_or_range.last <= self.last

        return False

    def overlaps(self, other: VerseRange):
        return (
            (other.first <= self.last and self.first <= other.last) or
            (self.first <= other.last and other.first <= self.last) or
            other in self or
            self in other
        )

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

class VerseCollection:
    """
    Collection of verses. This can be a combination of independent `Verse`s, `VerseRange`s, or both.

    Attributes:
        _verses (list[Verse | VerseRange]): The verses in the collection.
    """

    def __init__(self, verses: list[Verse | VerseRange] | None = None, *, assume_verses_are_sorted = False, copy_verses = False):
        if verses is None:
            self._verses = []
        else:
            if copy_verses:
                verses = [verse_or_range.copy() for verse_or_range in verses]

            self._verses = (
                verses if assume_verses_are_sorted else VerseCollection._organize_verses(verses)
            )

    def copy(self):
        return VerseCollection(self._verses, assume_verses_are_sorted=True, copy_verses=True)

    def __eq__(self, other: object):
        return isinstance(other, VerseCollection) and self._verses == other._verses

    # TODO: Update this function to display the verses properly
    def __str__(self):
        return str(self._verses)

    def __repr__(self):
        return f"VerseCollection({self})"

    @staticmethod
    def _organize_verses(unorganized_verses: list[Verse | VerseRange]) -> list[Verse | VerseRange]:
        """
        Private, static method to organize `self.verse_list`.

        Args:
            unorganized_verses (list[Verse | VerseRange]): The unorganized list of verses that were plugged into `VerseCollection`'s constructor.
        """

        if len(unorganized_verses) == 0:
            return unorganized_verses

        unorganized_verses.sort(key=lambda verse_or_range: (
            verse_or_range.first if isinstance(verse_or_range, VerseRange) else verse_or_range
        ))

        organized_verses = [unorganized_verses[0]]

        for unorganized_verse_or_range in unorganized_verses:
            organized_verse_or_range = organized_verses[-1]

            if isinstance(organized_verse_or_range, Verse):
                organized_verse = organized_verse_or_range

                # Handle `Verse` and `Verse`
                if isinstance(unorganized_verse_or_range, Verse):
                    unorganized_verse = unorganized_verse_or_range

                    if organized_verse == unorganized_verse:
                        pass
                    elif organized_verse.next_verse == organized_verse:
                        organized_verses[-1] = VerseRange(organized_verse, organized_verse)
                    else:
                        organized_verses.append(unorganized_verse)
                # Handle `Verse` and `VerseRange`
                else:
                    unorganized_range = unorganized_verse_or_range

                    if organized_verse in unorganized_range:
                        organized_verses[-1] = unorganized_range
                    elif organized_verse.next_verse in unorganized_range:
                        unorganized_range.first = organized_verse

                        organized_verses[-1] = unorganized_range
                    else:
                        organized_verses.append(unorganized_range)
            else:
                organized_range = organized_verse_or_range

                # Handle `VerseRange` and `Verse`
                if isinstance(unorganized_verse_or_range, Verse):
                    unorganized_verse = unorganized_verse_or_range

                    if unorganized_verse in organized_range:
                        pass
                    elif organized_range.last.next_verse == unorganized_verse:
                        organized_range.last = unorganized_verse
                    else:
                        organized_verses.append(unorganized_verse)
                # Handle `VerseRange` and `VerseRange`
                else:
                    unorganized_range = unorganized_verse_or_range
            
                    if organized_range.last.next_verse == unorganized_range.first:
                        organized_range.last = unorganized_range.last
                    elif organized_range in unorganized_range:
                        organized_verses[-1] = unorganized_range
                    elif unorganized_range in organized_range:
                        organized_verses[-1] = organized_range
                    elif organized_range.overlaps(unorganized_range):
                        organized_verses[-1] = organized_range | unorganized_range
                    else:
                        organized_verses.append(unorganized_range)

        return organized_verses
