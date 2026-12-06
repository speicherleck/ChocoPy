from __future__ import annotations

from .base import ChocoPyType, ClassType
from .scope import Scope


class TypeEnvironment:
    def __init__(
        self,
        current_class: ClassType | None = None,
        global_scope: Scope | None = None,
        local: Scope | None = None,
        method_environment: dict[tuple[ClassType, str], ChocoPyType] | None = None,
        return_type: ChocoPyType | None = None,
    ):
        self.current_class = current_class

        self.local = local if local is not None else Scope()

        self.global_scope = global_scope if global_scope is not None else self.local

        self.method_environment = (
            method_environment if method_environment is not None else {}
        )

        self.return_type = return_type

    def with_class(self, class_type: ClassType) -> TypeEnvironment:
        return TypeEnvironment(
            current_class=class_type,
            global_scope=self.global_scope,
            local=self.local,
            method_environment=self.method_environment,
            return_type=self.return_type,
        )

    def with_local(self, local: Scope) -> TypeEnvironment:
        return TypeEnvironment(
            current_class=self.current_class,
            global_scope=self.global_scope,
            local=local,
            method_environment=self.method_environment,
            return_type=self.return_type,
        )

    def with_return_type(self, return_type: ChocoPyType) -> TypeEnvironment:
        return TypeEnvironment(
            current_class=self.current_class,
            global_scope=self.global_scope,
            local=self.local,
            method_environment=self.method_environment,
            return_type=return_type,
        )
