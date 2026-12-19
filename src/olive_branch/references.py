from olive_branch.parsing.iterators import VerseIterator
from olive_branch.parsing.parser import Parser
from olive_branch.verses import Verse, VerseRange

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

    def get_as_verse(self):
        if len(self._verses) == 1 and isinstance(verse := self._verses[0], Verse):
            return verse

        raise Exception("Contains more than just one verse")

    def get_as_verse_range(self):
        if len(self._verses) == 1 and isinstance(verse_range := self._verses[0], VerseRange):
            return verse_range

        raise Exception(f"`{ScriptureReference.__name__}` isn't a continuous range of verses")

    def join(self, other: ScriptureReference | str):
        if isinstance(other, str):
            other = ScriptureReference(other)

        return ScriptureReference.create_from_verses([*self._verses, *other._verses])

    def split_by_book(self):
        return self._split_by_book_or_chapter(split_by_book=True)

    def split_by_chapter(self):
        return self._split_by_book_or_chapter(split_by_book=False)

    def split_by_verse(self):
        return (ScriptureReference.create_from_verses([verse]) for verse in self.verse_iter)

    def _split_by_book_or_chapter(self, *, split_by_book: bool):
        it = VerseIterator(self._verses)

        if split_by_book:
            get_verses_fn = it.get_all_verses_in_current_book
        else:
            get_verses_fn = it.get_all_verses_in_current_chapter
        
        while it.not_done:
            verses = list(get_verses_fn())

            yield ScriptureReference.create_from_verses(verses)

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

    @property
    def verse_iter(self):
        for verse_or_range in self._verses:
            if isinstance(verse_or_range, Verse):
                yield verse_or_range
            else:
                yield from verse_or_range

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
