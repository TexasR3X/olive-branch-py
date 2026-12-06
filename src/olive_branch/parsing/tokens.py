class RootToken:
    def __init__(self, books: list[BookToken | BookRangeToken]):
        self.books = books

    def __repre__(self):
        return f"RootToken{self.books}"

class BookToken:
    def __init__(self, chapters: list[ChapterToken | ChapterRangeToken]):
        self.chapters = chapters

    def __repre__(self):
        return f"BookToken{self.chapters}"

class BookRangeToken:
    def __init__(self, first: BookToken, last: BookToken):
        self.first = first
        self.last = last

    def __repre__(self):
        return f"BookRangeToken({self.first}, {self.last})"

class ChapterToken:
    def __init__(self, verses: list[VerseToken | VerseRangeToken]):
        self.verses = verses

    def __repre__(self):
        return f"ChapterToken{self.verses}"

class ChapterRangeToken:
    def __init__(self, first: ChapterToken, last: ChapterToken):
        self.first = first
        self.last = last

    def __repre__(self):
        return f"ChapterRangeToken({self.first}, {self.last})"

class VerseToken:
    def __init__(self, verse: int):
        self.verse = verse

    def __repre__(self):
        return f"VerseToken({self.verse})"

class VerseRangeToken:
    def __init__(self, first: VerseToken, last: VerseToken):
        self.first = first
        self.last = last

    def __repre__(self):
        return f"VerseRangeToken({self.first}, {self.last})"
