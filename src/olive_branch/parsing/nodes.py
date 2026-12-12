class Node[ChildrenType: Node | RangeNode | None]:
    def __init__(self):
        self._children: list[ChildrenType] = []
        self._parent: Node | RangeNode | None

    def __len__(self):
        return len(self._children)

    def __getitem__(self, index) -> ChildrenType:
        return self._children[index]

    def __iter__(self):
        return iter(self._children)

    def add_child(self, child: ChildrenType):
        if child is None:
            raise Exception("`add_child()` cannot be called on a `Node` with `ChildrenType` of `None`")

        child._parent = self

        self._children.append(child)

    def uproot_ancestor[T: Node](self, uproot_type: type[T]):
        if isinstance(self, uproot_type):
            range_node = RangeNode[T]()

            for child in self._children:
                range_node.add_child(child)

            self._children.clear()

            self.add_child(range_node)
        elif self._parent is None:
            raise Exception("Cannot uproot root node")
        elif isinstance(self._parent, RangeNode):
            raise Exception("Cannot uproot root node")
        else:
            self._parent.uproot_ancestor(uproot_type)

class RangeNode[ChildrenType: Node](Node[ChildrenType]):
    ...

class VerseNode(Node[None]):
    ...

class VerseRangeNode(RangeNode[VerseNode]):
    ...

class ChapterNode(Node[VerseNode | VerseRangeNode]):
    ...

class ChapterRangeNode(RangeNode[ChapterNode]):
    ...

class BookNode(Node[ChapterNode | ChapterRangeNode]):
    ...

class BookRangeNode(RangeNode[BookNode]):
    ...

class RootNode(Node[BookNode | BookRangeNode]):
    ...
