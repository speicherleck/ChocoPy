from __future__ import annotations


class ChocoPyType:
    def __eq__(self, other: object) -> bool:
        return isinstance(other, ChocoPyType) and self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)

    def __init__(self, name: str):
        self.name = name

    def __repr__(self) -> str:
        return self.name

    def is_assignable_to(self, other: ChocoPyType) -> bool:
        if self == other:
            return True

        return self == NONE and isinstance(other, (ClassType, ListType))


class ClassType(ChocoPyType):
    def __eq__(self, other: object) -> bool:
        return isinstance(other, ClassType) and self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)

    def __init__(self, name: str, parent: ClassType | None):
        super().__init__(name)

        self.attributes: list[tuple[str, ChocoPyType]] = []

        self.methods: list[tuple[str, FunctionType]] = []

        self.parent = parent

    def is_assignable_to(self, other: ChocoPyType) -> bool:
        if self == other:
            return True

        if isinstance(other, ClassType):
            if self.parent is None:
                return False

            return self.parent.is_assignable_to(other)

        return super().is_assignable_to(other)


class FunctionType(ChocoPyType):
    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, FunctionType)
            and self.parameters == other.parameters
            and self.return_type == other.return_type
        )

    def __hash__(self) -> int:
        return hash((tuple(self.parameters), self.return_type))

    def __init__(
        self,
        parameters: list[ChocoPyType],
        return_type: ChocoPyType,
    ):
        super().__init__(self._signature_name(parameters, return_type))

        self.parameters = parameters

        self.return_type = return_type

    @staticmethod
    def _signature_name(parameters: list[ChocoPyType], return_type: ChocoPyType) -> str:
        params = ", ".join(str(parameter) for parameter in parameters)

        return f"({params}) -> {return_type}"


class ListType(ChocoPyType):
    def __init__(self, element_type: ChocoPyType):
        super().__init__(f"[{element_type}]")

        self.element_type = element_type

    def is_assignable_to(self, other: ChocoPyType) -> bool:
        if self == other:
            return True

        if isinstance(other, ListType):
            return self.element_type.is_assignable_to(other.element_type)

        return super().is_assignable_to(other)


class MethodType(FunctionType):
    def __init__(
        self,
        parameters: list[ChocoPyType],
        return_type: ChocoPyType,
        self_class: ClassType,
    ):
        super().__init__(parameters, return_type)

        self.self_class = self_class


BOOLEAN = ChocoPyType("boolean")

INTEGER = ChocoPyType("integer")

NONE = ChocoPyType("None")

OBJECT = ClassType("object", None)

STRING = ChocoPyType("string")
