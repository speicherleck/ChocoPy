from pathlib import Path
from typing import ClassVar

from lark import Lark, Tree
from lark.indenter import Indenter

from chocopy.io import read_source


class ChocoPyIndenter(Indenter):
    CLOSE_PAREN_types: ClassVar[list[str]] = ["CLOSE_BRACKET", "CLOSE_PAREN"]

    DEDENT_type = "DEDENT"

    INDENT_type = "INDENT"

    NL_type = "LINE_BREAK"

    OPEN_PAREN_types: ClassVar[list[str]] = ["OPEN_BRACKET", "OPEN_PAREN"]

    tab_len = 8


_grammar_path = Path(__file__).parent / "lark" / "chocopy.lark"

_parser = Lark(
    _grammar_path.read_text(encoding="utf-8"),
    parser="lalr",
    postlex=ChocoPyIndenter(),
    start="program",
)


def parse_file(path: str | Path) -> Tree:
    return parse_program(read_source(path))


def parse_program(source: str) -> Tree:
    if not source.strip():
        return Tree("program", [])

    return _parser.parse(source)
