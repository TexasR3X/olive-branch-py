import re
from enum import StrEnum
from olive_branch.internal.parsing.regexes import REGEX_ALMA, REGEX_ENOS, REGEX_ETHER, REGEX_FIRST_NEPHI, REGEX_FOURTH_NEPHI, REGEX_HELAMAN, REGEX_JACOB, REGEX_JAROM, REGEX_MORMON, REGEX_MORONI, REGEX_MOSIAH, REGEX_OMNI, REGEX_SECOND_NEPHI, REGEX_THIRD_NEPHI, REGEX_WORDS_OF_MORMON

class Book:
    """
    Book of scripture.

    Attributes:
        name (Book.Name): Name of the book.
        regex (re.Pattern[str]): Regex matching the book's name.
        chapter_lens (tuple[None, int, int, int, ...]): The lengths of each chapter in the book.
    """

    def __init__(self, *, name: Book.Name, chapter_lens: tuple, regex: re.Pattern[str]):
        """
        **Important Note:** \\
        This constructor is only ment to be called at project start up,
        by Olive Branch. Calling it later with likely result in errors.
        """

        self.name = name
        self.regex = regex
        self.chapter_lens = chapter_lens
        self._order: int | None = None

    def __eq__(self, other: object):
        return isinstance(other, Book) and self.name == other.name

    def __lt__(self, other: Book):
        return self != other and self.order < other.order

    def __le__(self, other: Book):
        return self == other or self < other

    def __gt__(self, other: Book):
        return self != other and self.order > other.order

    def __ge__(self, other: Book):
        return self == other or self > other

    def __str__(self):
        return str(self.name)

    def __repr__(self):
        return f"Book({self.name})"

    def contains_chapter(self, chapter: int):
        return 1 <= chapter <= self.chapter_count

    @property
    def order(self):
        """
        Getter that gets the order of the book with regard to the other books.

        Note that `self.order` will likely change in the future.
        """

        # **Internal Developer Note:**
        # This getter acts as a lazy loader for the order, which is nessesary
        # because all instances of `Book` are created before `BOOK_OF_MORMON_BOOKS`
        # is declared. `self.order` should be changed eventually though.

        if self._order is None:
            self._order = BOOK_OF_MORMON_BOOKS.index(self)

        return self._order

    @property
    def chapter_count(self):
        return len(self.chapter_lens) - 1

    @property
    def next_book(self) -> Book:
        """
        Getter that gets the next book.

        Raises:
            IndexError: When called by the very last book.
        """

        return BOOK_OF_MORMON_BOOKS[self.order + 1] # type: ignore

    @property
    def is_last_book(self):
        return self == MORONI

    @property
    def is_not_last_book(self):
        return self != MORONI

    class Name(StrEnum):
        """
        Name of a book of scripture.
        """

        FIRST_NEPHI = "1 Nephi"
        SECOND_NEPHI = "2 Nephi"
        JACOB = "Jacob"
        ENOS = "Enos"
        JAROM = "Jarom"
        OMNI = "Omni"
        WORDS_OF_MORMON = "Words of Mormon"
        MOSIAH = "Mosiah"
        ALMA = "Alma"
        HELAMAN = "Helaman"
        THIRD_NEPHI = "3 Nephi"
        FOURTH_NEPHI = "4 Nephi"
        MORMON = "Mormon"
        ETHER = "Ether"
        MORONI = "Moroni"

FIRST_NEPHI = Book(
    name=Book.Name.FIRST_NEPHI,
    regex=REGEX_FIRST_NEPHI,
    chapter_lens=(None, 20, 24, 31, 38, 22, 6, 22, 38, 6, 22, 36, 23, 42, 30, 36, 39, 55, 25, 24, 22, 26, 31)
)

SECOND_NEPHI = Book(
    name=Book.Name.SECOND_NEPHI,
    regex=REGEX_SECOND_NEPHI,
    chapter_lens=(None, 32, 30, 25, 35, 34, 18, 11, 25, 54, 25, 8, 22, 26, 6, 30, 13, 25, 22, 21, 34, 16, 6, 22, 32, 30, 33, 35, 32, 14, 18, 21, 9, 15)
)

JACOB = Book(
    name=Book.Name.JACOB,
    regex=REGEX_JACOB,
    chapter_lens=(None, 19, 35, 14, 18, 77, 13, 27)
)

ENOS = Book(
    name=Book.Name.ENOS,
    regex=REGEX_ENOS,
    chapter_lens=(None, 27)
)

JAROM = Book(
    name=Book.Name.JAROM,
    regex=REGEX_JAROM,
    chapter_lens=(None, 15)
)

OMNI = Book(
    name=Book.Name.OMNI,
    regex=REGEX_OMNI,
    chapter_lens=(None, 30)
)

WORDS_OF_MORMON = Book(
    name=Book.Name.WORDS_OF_MORMON,
    regex=REGEX_WORDS_OF_MORMON,
    chapter_lens=(None, 18)
)

MOSIAH = Book(
    name=Book.Name.MOSIAH,
    regex=REGEX_MOSIAH,
    chapter_lens=(None, 18, 41, 27, 30, 15, 7, 33, 21, 19, 22, 29, 37, 24, 12, 31, 15, 20, 35, 29, 26, 36, 16, 39, 25, 24, 39, 37, 19, 47)
)

ALMA = Book(
    name=Book.Name.ALMA,
    regex=REGEX_ALMA,
    chapter_lens=(None, 33, 38, 27, 20, 62, 8, 27, 32, 34, 32, 46, 37, 31, 29, 19, 21, 39, 43, 36, 30, 23, 35, 18, 30, 17, 37, 30, 14, 17, 60, 38, 43, 23, 41, 16, 30, 47, 15, 19, 26, 15, 31, 54, 24, 24, 41, 36, 25, 30, 40, 37, 40, 23, 24, 35, 57, 36, 41, 13, 36, 21, 52, 17)
)

HELAMAN = Book(
    name=Book.Name.HELAMAN,
    regex=REGEX_HELAMAN,
    chapter_lens=(None, 34, 14, 37, 26, 52, 41, 29, 28, 41, 19, 38, 26, 39, 31, 17, 25)
)

THIRD_NEPHI = Book(
    name=Book.Name.THIRD_NEPHI,
    regex=REGEX_THIRD_NEPHI,
    chapter_lens=(None, 30, 19, 26, 33, 26, 30, 26, 25, 22, 19, 41, 48, 34, 27, 24, 20, 25, 39, 36, 46, 29, 17, 14, 18, 6, 21, 33, 40, 9, 2)
)

FOURTH_NEPHI = Book(
    name=Book.Name.FOURTH_NEPHI,
    regex=REGEX_FOURTH_NEPHI,
    chapter_lens=(None, 49)
)

MORMON = Book(
    name=Book.Name.MORMON,
    regex=REGEX_MORMON,
    chapter_lens=(None, 19, 29, 22, 23, 24, 22, 10, 41, 37)
)

ETHER = Book(
    name=Book.Name.ETHER,
    regex=REGEX_ETHER,
    chapter_lens=(None, 43, 25, 28, 19, 6, 30, 27, 26, 35, 34, 23, 41, 31, 31, 34)
)

MORONI = Book(
    name=Book.Name.MORONI,
    regex=REGEX_MORONI,
    chapter_lens=(None, 4, 3, 4, 3, 2, 9, 48, 30, 26, 34)
)

BOOK_OF_MORMON_BOOKS = (
    None,
    FIRST_NEPHI,
    SECOND_NEPHI,
    JACOB,
    ENOS,
    JAROM,
    OMNI,
    WORDS_OF_MORMON,
    MOSIAH,
    ALMA,
    HELAMAN,
    THIRD_NEPHI,
    FOURTH_NEPHI,
    MORMON,
    ETHER,
    MORONI
)
"""
Tuple of all the books of scripture in the Book of Mormon.
"""

def get_book_from_str(name: str):
    """
    Gets the book that matches the inputted book name.

    Args:
        name (str): Name of a book.
    """

    for book in BOOK_OF_MORMON_BOOKS:
        if book is not None and book.regex.fullmatch(name):
            return book

    raise Exception("Name doesn't match any book")
