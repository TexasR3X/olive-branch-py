from olive_branch.parsing.parser import Parser
from olive_branch.verses import Verse, VerseCollection, VerseRange

class ScriptureReference(VerseCollection):
    """
    Container for storing and working with a scripture reference.
    """

    def __init__(self, *refs: str):
        merged_ref = ";".join(refs)

        verses = Parser.parse(merged_ref)

        super().__init__(verses)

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

        raise Exception("Isn't a continuous range of verses")

    def join(self, other: ScriptureReference | str):
        if isinstance(other, str):
            other = ScriptureReference(other)

        return ScriptureReference._create_with_verse_collection_init([*self._verses, *other._verses])

    @classmethod
    def _create_with_verse_collection_init(cls, *args, **kwargs):
        instance = cls.__new__(cls)

        VerseCollection.__init__(instance, *args, **kwargs)

        return instance
