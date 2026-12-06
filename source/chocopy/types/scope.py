from dataclasses import dataclass

from .base import ChocoPyType


@dataclass
class Symbol:
    name: str
    type: ChocoPyType


class Scope:
    def __init__(self, parent: Scope | None = None):
        self.global_names: set[str] = set()

        self.nonlocal_names: set[str] = set()

        self.parent = parent

        self.symbols: dict[str, Symbol] = {}

    def define(self, name: str, type_: ChocoPyType) -> None:
        self.symbols[name] = Symbol(name, type_)

    def lookup(self, name: str) -> Symbol | None:
        scope: Scope | None = self

        while scope is not None:
            if name in scope.symbols:
                return scope.symbols[name]

            scope = scope.parent

        return None
