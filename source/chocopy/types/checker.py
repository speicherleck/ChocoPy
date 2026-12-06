from lark import Token, Tree

from chocopy.diagnostics import DiagnosticManager

from .base import (
    BOOLEAN,
    INTEGER,
    NONE,
    OBJECT,
    STRING,
    ChocoPyType,
    ClassType,
    FunctionType,
    ListType,
    MethodType,
)
from .environment import TypeEnvironment
from .scope import Scope, Symbol


class TypeChecker:
    def __init__(self) -> None:
        self.diagnostics = DiagnosticManager()
        self.global_env = TypeEnvironment()

        self._install_builtins(self.global_env)

    def _check_arguments(
        self,
        arguments: Tree | None,
        environment: TypeEnvironment,
        parameters: list[ChocoPyType],
    ) -> None:
        expressions = self._extract_argument_expressions(arguments)

        if len(expressions) != len(parameters):
            self.diagnostics.error(
                f"Expected {len(parameters)} arguments, got {len(expressions)}"
            )

            return

        for expression, parameter_type in zip(expressions, parameters):
            expression_type = self.visit(expression, environment)

            if not expression_type.is_assignable_to(parameter_type):
                self.diagnostics.error(
                    f"Cannot pass {expression_type} where {parameter_type} is expected"
                )

    def _check_binary_bool(
        self, environment: TypeEnvironment, node: Tree, operator: str
    ) -> ChocoPyType:
        if len(node.children) == 1:
            return self.visit(node.children[0], environment)

        left_type = self.visit(node.children[0], environment)
        right_type = self.visit(node.children[2], environment)

        if left_type != BOOLEAN or right_type != BOOLEAN:
            self.diagnostics.error(
                f"{operator} requires bool operands, got {left_type} and {right_type}"
            )

        return BOOLEAN

    def _check_len_call(self, environment: TypeEnvironment, node: Tree) -> ChocoPyType:
        arguments = node.children[1]

        expressions = self._extract_argument_expressions(arguments)

        if len(expressions) != 1:
            self.diagnostics.error("len() takes exactly one argument")

            return INTEGER

        argument_type = self.visit(expressions[0], environment)

        if argument_type != STRING and (not isinstance(argument_type, ListType)):
            self.diagnostics.error(f"len() requires str or list, got {argument_type}")

        return INTEGER

    def _check_print_call(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        arguments = node.children[1]

        expressions = self._extract_argument_expressions(arguments)

        for expression in expressions:
            expression_type = self.visit(expression, environment)

            if expression_type not in (INTEGER, BOOLEAN, STRING):
                self.diagnostics.error(f"Cannot print {expression_type}")

        return NONE

    def _check_program(self, node: Tree, environment: TypeEnvironment) -> None:
        for child in node.children:
            if isinstance(child, Tree):
                self.visit(child, environment)

    def _collect_class_definition(
        self, node: Tree, environment: TypeEnvironment
    ) -> None:
        class_name = node.children[0].value
        parent_name = node.children[1].value
        parent = environment.local.lookup(parent_name)
        parent_type = parent.type if parent is not None else None
        if parent_type is None:
            self.diagnostics.error(f"Undefined class: {parent_name}")
            parent_type = OBJECT
        elif not isinstance(parent_type, ClassType):
            self.diagnostics.error(
                f"Class {class_name} cannot inherit from {parent_type}"
            )
            parent_type = OBJECT
        class_type = ClassType(class_name, parent_type)
        environment.local.define(class_name, class_type)

    def _collect_function_definition(
        self, node: Tree, environment: TypeEnvironment
    ) -> None:
        name, parameters, return_type = self._extract_function_signature(
            node, environment
        )
        environment.local.define(
            name, FunctionType([parameter[1] for parameter in parameters], return_type)
        )

    def _collect_program(self, node: Tree, environment: TypeEnvironment) -> None:
        for child in node.children:
            if not isinstance(child, Tree):
                continue
            if child.data != "definition":
                continue
            definition = child.children[0]
            if definition.data == "class_definition":
                self._collect_class_definition(definition, environment)
            elif definition.data == "function_definition":
                self._collect_function_definition(definition, environment)
            elif definition.data == "variable_definition":
                self._collect_variable_definition(definition, environment)

    def _collect_variable_definition(
        self, node: Tree, environment: TypeEnvironment
    ) -> None:
        typed_variable = node.children[0]
        name = typed_variable.children[0].value
        variable_type = self.visit(typed_variable.children[1], environment)
        environment.local.define(name, variable_type)

    def _extract_argument_expressions(
        self, arguments: Tree | None
    ) -> list[Tree | Token]:
        if arguments is None:
            return []
        return [
            child
            for child in arguments.children
            if not (isinstance(child, Token) and child.value == ",")
        ]

    def _extract_function_signature(
        self, node: Tree, environment: TypeEnvironment
    ) -> tuple[str, list[tuple[str, ChocoPyType]], ChocoPyType]:
        name = node.children[0].value
        parameters: list[tuple[str, ChocoPyType]] = []
        return_type: ChocoPyType = NONE
        for child in node.children[1:]:
            if child is None:
                continue
            if isinstance(child, Tree) and child.data == "typed_variable":
                parameter_name = child.children[0].value
                parameter_type = self.visit(child.children[1], environment)
                parameters.append((parameter_name, parameter_type))
            elif isinstance(child, Tree) and child.data == "type":
                return_type = self.visit(child, environment)
            elif isinstance(child, Token) and child.type == "LINE_BREAK":
                break
        return (name, parameters, return_type)

    def _install_builtins(self, environment: TypeEnvironment) -> None:
        environment.local.define("object", OBJECT)
        environment.local.define("int", INTEGER)
        environment.local.define("bool", BOOLEAN)
        environment.local.define("str", STRING)
        environment.local.define("len", FunctionType([], INTEGER))
        environment.local.define("print", FunctionType([], NONE))

    def _lookup_attribute(self, class_type: ClassType, name: str) -> ChocoPyType | None:
        current_type: ClassType | None = class_type
        while current_type is not None:
            for attribute_name, attribute_type in current_type.attributes:
                if attribute_name == name:
                    return attribute_type
            current_type = current_type.parent
        return None

    def _lookup_method(self, class_type: ClassType, name: str) -> MethodType | None:
        current_type: ClassType | None = class_type
        while current_type is not None:
            for method_name, method_type in current_type.methods:
                if method_name == name:
                    if isinstance(method_type, MethodType):
                        return method_type
                    return None
            current_type = current_type.parent
        return None

    def _resolve_constructor_params(self, class_type: ClassType) -> list[ChocoPyType]:
        initializer_method = self._lookup_method(class_type, "__init__")
        if initializer_method is None:
            return []
        return initializer_method.parameters

    def _resolve_identifier(
        self, name: str, environment: TypeEnvironment
    ) -> Symbol | None:
        if name in environment.local.global_names:
            return environment.global_scope.lookup(name)
        if name in environment.local.nonlocal_names:
            return (
                environment.local.parent.lookup(name)
                if environment.local.parent is not None
                else None
            )
        return environment.local.lookup(name)

    def check(self, tree: Tree) -> None:
        self._collect_program(tree, self.global_env)
        self._check_program(tree, self.global_env)

    def visit(
        self, node: Tree | Token | None, environment: TypeEnvironment
    ) -> ChocoPyType:
        if node is None:
            return NONE
        if isinstance(node, Token):
            return self.visit_token(node, environment)
        method = getattr(self, f"visit_{node.data}", self.visit_default)
        return method(node, environment)

    def visit_and_expression(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        return self._check_binary_bool(node, environment, "and")

    def visit_attribute_access(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        object_type = self.visit(node.children[0], environment)
        attribute_name = node.children[1].value
        if not isinstance(object_type, ClassType):
            self.diagnostics.error(
                f"Cannot access attribute {attribute_name} on {object_type}"
            )
            return NONE
        attribute_type = self._lookup_attribute(object_type, attribute_name)
        if attribute_type is None:
            self.diagnostics.error(
                f"Attribute {attribute_name} not found on {object_type}"
            )
            return NONE
        return attribute_type

    def visit_block(self, node: Tree, environment: TypeEnvironment) -> ChocoPyType:
        block_scope = Scope(environment.local)
        block_environment = environment.with_local(block_scope)
        for child in node.children:
            if isinstance(child, Tree):
                self.visit(child, block_environment)
        return NONE

    def visit_class_definition(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        class_name = node.children[0].value
        class_symbol = environment.local.lookup(class_name)
        if class_symbol is None or not isinstance(class_symbol.type, ClassType):
            self.diagnostics.error(f"Class {class_name} not found")
            return NONE
        class_type = class_symbol.type
        class_body = next(
            child
            for child in node.children
            if isinstance(child, Tree) and child.data == "class_body"
        )
        for item in class_body.children:
            if not isinstance(item, Tree) or item.data != "function_definition":
                continue
            method_name, parameters, return_type = self._extract_function_signature(
                item, environment
            )
            parameter_types = [parameter[1] for parameter in parameters]
            if parameter_types and parameters[0][0] == "self":
                parameter_types = parameter_types[1:]
            method_type = MethodType(parameter_types, return_type, class_type)
            class_type.methods.append((method_name, method_type))
            environment.method_environment[class_type, method_name] = method_type
        class_environment = environment.with_class(class_type)
        for item in class_body.children:
            if not isinstance(item, Tree):
                continue
            if item.data == "function_definition":
                self.visit_function_definition(item, class_environment, is_method=True)
            else:
                self.visit(item, class_environment)
        return NONE

    def visit_comparison(self, node: Tree, environment: TypeEnvironment) -> ChocoPyType:
        if len(node.children) == 1:
            return self.visit(node.children[0], environment)
        left_type = self.visit(node.children[0], environment)
        operator = node.children[1].children[0].value
        right_type = self.visit(node.children[2], environment)
        if operator == "is":
            if not (
                isinstance(left_type, (ClassType, ListType))
                and isinstance(right_type, (ClassType, ListType))
            ):
                self.diagnostics.error("is requires object operands")
            return BOOLEAN
        if operator in ("==", "!="):
            if left_type != right_type and (
                not (
                    isinstance(left_type, (ClassType, ListType))
                    and isinstance(right_type, (ClassType, ListType))
                )
            ):
                self.diagnostics.error(
                    f"Cannot compare {left_type} and {right_type} with {operator}"
                )
            return BOOLEAN
        if operator in ("<", ">", "<=", ">="):
            if left_type not in (INTEGER, STRING) or left_type != right_type:
                self.diagnostics.error(
                    f"Cannot compare {left_type} and {right_type} with {operator}"
                )
            return BOOLEAN
        return BOOLEAN

    def visit_conditional_expression(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        then_type = self.visit(node.children[0], environment)
        condition_type = self.visit(node.children[1], environment)
        else_type = self.visit(node.children[2], environment)
        if condition_type != BOOLEAN:
            self.diagnostics.error(
                f"Conditional condition must be bool, got {condition_type}"
            )
        if then_type == else_type:
            return then_type
        if then_type.is_assignable_to(else_type):
            return else_type
        if else_type.is_assignable_to(then_type):
            return then_type
        self.diagnostics.error(
            f"Incompatible conditional branches: {then_type} and {else_type}"
        )
        return then_type

    def visit_default(self, node: Tree, environment: TypeEnvironment) -> ChocoPyType:
        for child in node.children:
            if child is not None:
                self.visit(child, environment)
        return NONE

    def visit_for_statement(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        variable_token = node.children[0]
        iteration_expression = node.children[1]
        block = node.children[2]
        iteration_type = self.visit(iteration_expression, environment)
        if not isinstance(iteration_type, ListType):
            self.diagnostics.error(f"Cannot iterate over {iteration_type}")
        else:
            environment.local.define(variable_token.value, iteration_type.element_type)
        self.visit(block, environment)
        return NONE

    def visit_function_body(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        for child in node.children:
            if isinstance(child, Tree):
                self.visit(child, environment)
        return NONE

    def visit_function_call(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        name_token = node.children[0]
        name = name_token.value
        if name == "len":
            return self._check_len_call(node, environment)
        if name == "print":
            return self._check_print_call(node, environment)
        symbol = environment.local.lookup(name)
        if symbol is None:
            self.diagnostics.error(f"Undefined function: {name}")
            return NONE
        function_type = symbol.type
        if isinstance(function_type, ClassType):
            constructor_params = self._resolve_constructor_params(function_type)
            self._check_arguments(node.children[1], constructor_params, environment)
            return function_type
        if not isinstance(function_type, FunctionType):
            self.diagnostics.error(f"{name} is not callable")
            return NONE
        self._check_arguments(node.children[1], function_type.parameters, environment)
        return function_type.return_type

    def visit_function_definition(
        self, node: Tree, environment: TypeEnvironment, *, is_method: bool = False
    ) -> ChocoPyType:
        name, parameters, return_type = self._extract_function_signature(
            node, environment
        )
        if not is_method:
            environment.local.define(
                name,
                FunctionType([parameter[1] for parameter in parameters], return_type),
            )
        function_scope = Scope(environment.local)
        for parameter_name, parameter_type in parameters:
            function_scope.define(parameter_name, parameter_type)
        if is_method and environment.current_class is not None:
            function_scope.define("self", environment.current_class)
        function_environment = environment.with_local(function_scope).with_return_type(
            return_type
        )
        function_body = next(
            child
            for child in node.children
            if isinstance(child, Tree) and child.data == "function_body"
        )
        self.visit(function_body, function_environment)
        return NONE

    def visit_global_declaration(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        name = node.children[0].value
        environment.local.global_names.add(name)
        if environment.global_scope.lookup(name) is None:
            self.diagnostics.error(f"Global name {name} is not defined")
        return NONE

    def visit_if_statement(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        children = [child for child in node.children if child is not None]
        index = 0
        while index < len(children):
            child = children[index]
            if isinstance(child, Tree) and child.data == "block":
                self.visit(child, environment)
                index += 1
            else:
                condition_type = self.visit(child, environment)
                if condition_type != BOOLEAN:
                    self.diagnostics.error(
                        f"If condition must be bool, got {condition_type}"
                    )
                self.visit(children[index + 1], environment)
                index += 2
        return NONE

    def visit_list_literal(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        if not node.children:
            return ListType(NONE)
        arguments = node.children[0]
        expressions = [child for child in arguments.children if isinstance(child, Tree)]
        if not expressions:
            return ListType(NONE)
        element_type = self.visit(expressions[0], environment)
        for expression in expressions[1:]:
            expression_type = self.visit(expression, environment)
            if expression_type != element_type:
                self.diagnostics.error("List elements must have the same type")
        return ListType(element_type)

    def visit_literal(self, node: Tree, environment: TypeEnvironment) -> ChocoPyType:
        token = node.children[0]
        if token.type == "INTEGER":
            return INTEGER
        if token.type in ("STRING", "IDENTIFIER_STRING"):
            return STRING
        if token.type in ("TRUE", "FALSE"):
            return BOOLEAN
        return NONE

    def visit_method_call(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        object_type = self.visit(node.children[0], environment)
        method_name = node.children[1].value
        arguments = node.children[2]
        if not isinstance(object_type, ClassType):
            self.diagnostics.error(f"Cannot call method {method_name} on {object_type}")
            return NONE
        method_type = self._lookup_method(object_type, method_name)
        if method_type is None:
            self.diagnostics.error(f"Method {method_name} not found on {object_type}")
            return NONE
        self._check_arguments(arguments, method_type.parameters, environment)
        return method_type.return_type

    def visit_neg(self, node: Tree, environment: TypeEnvironment) -> ChocoPyType:
        operand_type = self.visit(node.children[0], environment)
        if operand_type != INTEGER:
            self.diagnostics.error(f"Cannot negate {operand_type}")
        return INTEGER

    def visit_nonlocal_declaration(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        name = node.children[0].value
        environment.local.nonlocal_names.add(name)
        if name in environment.local.symbols:
            self.diagnostics.error(f"nonlocal {name} already declared in local scope")
            return NONE
        scope = environment.local.parent
        found = False
        while scope is not None and scope is not environment.global_scope:
            if name in scope.symbols:
                found = True
                break
            scope = scope.parent
        if not found:
            self.diagnostics.error(f"nonlocal {name} not found in enclosing scope")
        return NONE

    def visit_not_operation(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        operand_type = self.visit(node.children[0], environment)
        if operand_type != BOOLEAN:
            self.diagnostics.error(f"not requires bool operand, got {operand_type}")
        return BOOLEAN

    def visit_or_expression(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        return self._check_binary_bool(node, environment, "or")

    def visit_product_expression(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        if len(node.children) == 1:
            return self.visit(node.children[0], environment)
        left_type = self.visit(node.children[0], environment)
        operator = node.children[1].children[0].value
        right_type = self.visit(node.children[2], environment)
        if left_type == INTEGER and right_type == INTEGER:
            return INTEGER
        self.diagnostics.error(
            f"Cannot apply {operator} to {left_type} and {right_type}"
        )
        return NONE

    def visit_simple_statement(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        if not node.children:
            return NONE
        first = node.children[0]
        if isinstance(first, Token) and first.type == "PASS":
            return NONE
        if isinstance(first, Token) and first.type == "RETURN":
            if len(node.children) > 1:
                expression_type = self.visit(node.children[1], environment)
                if environment.return_type is None:
                    self.diagnostics.error("Return outside function")
                elif not expression_type.is_assignable_to(environment.return_type):
                    self.diagnostics.error(
                        f"Cannot return {expression_type}, expected {environment.return_type}"
                    )
            elif (
                environment.return_type is not None and environment.return_type != NONE
            ):
                self.diagnostics.error(
                    f"Cannot return None, expected {environment.return_type}"
                )
            return NONE
        if isinstance(first, Tree) and first.data.startswith("target"):
            targets: list[Tree] = []
            expression_type = NONE
            for child in node.children:
                if isinstance(child, Tree) and child.data.startswith("target"):
                    targets.append(child)
                elif isinstance(child, Token) and child.value == "=":
                    continue
                else:
                    expression_type = self.visit(child, environment)
            for target in targets:
                target_type = self.visit(target, environment)
                if not expression_type.is_assignable_to(target_type):
                    self.diagnostics.error(
                        f"Cannot assign {expression_type} to {target_type}"
                    )
            return expression_type
        return self.visit(first, environment)

    def visit_simple_statement_line(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        return self.visit(node.children[0], environment)

    def visit_subscription(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        object_type = self.visit(node.children[0], environment)
        index_type = self.visit(node.children[1], environment)
        if not isinstance(object_type, ListType):
            self.diagnostics.error(f"Cannot index {object_type}")
            return NONE
        if index_type != INTEGER:
            self.diagnostics.error(f"List index must be int, got {index_type}")
        return object_type.element_type

    def visit_sum_expression(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        if len(node.children) == 1:
            return self.visit(node.children[0], environment)
        left_type = self.visit(node.children[0], environment)
        operator = node.children[1].children[0].value
        right_type = self.visit(node.children[2], environment)
        if operator == "+":
            if left_type == INTEGER and right_type == INTEGER:
                return INTEGER
            if left_type == STRING and right_type == STRING:
                return STRING
            if isinstance(left_type, ListType) and isinstance(right_type, ListType):
                if left_type.element_type != right_type.element_type:
                    self.diagnostics.error(
                        f"Cannot concatenate {left_type} and {right_type}"
                    )
                    return NONE
                return left_type
            self.diagnostics.error(f"Cannot add {left_type} and {right_type}")
            return NONE
        if operator == "-":
            if left_type == INTEGER and right_type == INTEGER:
                return INTEGER
            self.diagnostics.error(f"Cannot subtract {left_type} and {right_type}")
            return NONE
        return NONE

    def visit_target_attribute(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        object_type = self.visit(node.children[0], environment)
        attribute_name = node.children[1].value
        if not isinstance(object_type, ClassType):
            self.diagnostics.error(
                f"Cannot access attribute {attribute_name} on {object_type}"
            )
            return NONE
        attribute_type = self._lookup_attribute(object_type, attribute_name)
        if attribute_type is None:
            self.diagnostics.error(
                f"Attribute {attribute_name} not found on {object_type}"
            )
            return NONE
        return attribute_type

    def visit_target_identifier(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        name = node.children[0].value
        if name in environment.local.global_names:
            symbol = environment.global_scope.lookup(name)
        elif name in environment.local.nonlocal_names:
            symbol = (
                environment.local.parent.lookup(name)
                if environment.local.parent is not None
                else None
            )
        else:
            symbol = environment.local.lookup(name)
        if symbol is None:
            self.diagnostics.error(f"Undefined name: {name}")
            return NONE
        return symbol.type

    def visit_target_subscription(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        object_type = self.visit(node.children[0], environment)
        index_type = self.visit(node.children[1], environment)
        if not isinstance(object_type, ListType):
            self.diagnostics.error(f"Cannot index {object_type}")
            return NONE
        if index_type != INTEGER:
            self.diagnostics.error(f"List index must be int, got {index_type}")
        return object_type.element_type

    def visit_token(self, token: Token, environment: TypeEnvironment) -> ChocoPyType:
        if token.type == "INTEGER":
            return INTEGER
        if token.type in ("STRING", "IDENTIFIER_STRING"):
            return STRING
        if token.type == "IDENTIFIER":
            symbol = self._resolve_identifier(token.value, environment)
            if symbol is None:
                self.diagnostics.error(f"Undefined name: {token.value}")
                return NONE
            return symbol.type
        return NONE

    def visit_type(self, node: Tree, environment: TypeEnvironment) -> ChocoPyType:
        child = node.children[0]
        if isinstance(child, Tree):
            element_type = self.visit(child, environment)
            return ListType(element_type)
        if child.type == "IDENTIFIER":
            builtin_type = {
                "int": INTEGER,
                "bool": BOOLEAN,
                "str": STRING,
                "object": OBJECT,
            }.get(child.value)
            if builtin_type is not None:
                return builtin_type
            symbol = environment.local.lookup(child.value)
            if symbol is not None and isinstance(symbol.type, ClassType):
                return symbol.type
            self.diagnostics.error(f"Undefined type: {child.value}")
            return NONE
        if child.type == "IDENTIFIER_STRING":
            type_name = child.value.strip('"')
            builtin_type = {
                "int": INTEGER,
                "bool": BOOLEAN,
                "str": STRING,
                "object": OBJECT,
            }.get(type_name)
            if builtin_type is not None:
                return builtin_type
            symbol = environment.local.lookup(type_name)
            if symbol is not None and isinstance(symbol.type, ClassType):
                return symbol.type
            self.diagnostics.error(f"Undefined type: {type_name}")
            return NONE
        return NONE

    def visit_variable_definition(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        typed_variable, literal, *_ = node.children
        name_token = typed_variable.children[0]
        type_node = typed_variable.children[1]
        variable_name = name_token.value
        variable_type = self.visit(type_node, environment)
        literal_type = self.visit(literal, environment)
        if not literal_type.is_assignable_to(variable_type):
            self.diagnostics.error(f"Cannot assign {literal_type} to {variable_type}")
        environment.local.define(variable_name, variable_type)
        if environment.current_class is not None:
            environment.current_class.attributes.append((variable_name, variable_type))
        return variable_type

    def visit_while_statement(
        self, node: Tree, environment: TypeEnvironment
    ) -> ChocoPyType:
        condition, block = node.children
        condition_type = self.visit(condition, environment)
        if condition_type != BOOLEAN:
            self.diagnostics.error(
                f"While condition must be bool, got {condition_type}"
            )
        self.visit(block, environment)
        return NONE
