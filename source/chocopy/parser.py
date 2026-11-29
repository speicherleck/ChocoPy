from lark import Lark

grammar = r"""
start: SIGNED_INT

%import common.SIGNED_INT
%import common.WS

%ignore WS
"""

parser = Lark(grammar, parser="lalr")


def evaluate_expression(source: str) -> int:
    tree = parser.parse(source)

    return int(tree.children[0])
