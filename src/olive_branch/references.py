from olive_branch.parsing.parser import Parser
from olive_branch.verses import VerseCollection

class ScriptureReference(VerseCollection):
    """
    Container for storing and working with a scripture reference.
    """

    def __init__(self, ref: str):
        verses = Parser.parse(ref)

        super().__init__(verses)

    def __str__(self):
        return str(self._verses)

    def __repr__(self):
        return f"VerseCollection({self._verses})"
