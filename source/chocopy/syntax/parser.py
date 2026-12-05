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


def _normalize_lark_grammar(text: str) -> str:
    lines = text.splitlines()

    output: list[str] = []

    i = 0

    while i < len(lines):
        line = lines[i]

        stripped = line.strip()

        if (
            stripped.endswith(":")
            and not stripped.startswith("%")
            and not stripped.startswith("//")
            and ":" not in stripped[:-1]
        ):
            j = i + 1

            while j < len(lines):
                next_line = lines[j]

                next_stripped = next_line.strip()

                if not next_stripped or next_stripped.startswith("//"):
                    j += 1

                    continue

                if next_stripped.startswith("|"):
                    alternative = next_stripped[1:].strip()

                    output.append(f"{line} {alternative}")

                    i = j + 1

                    break

                output.append(line)

                i += 1

                break
            else:
                output.append(line)

                i += 1
        else:
            output.append(line)

            i += 1

    return "\n".join(output)


_grammar_path = Path(__file__).parent / "lark" / "chocopy.lark"

_parser = Lark(
    _normalize_lark_grammar(_grammar_path.read_text(encoding="utf-8")),
    parser="lalr",
    postlex=ChocoPyIndenter(),
    start="program",
)


def parse_file(path: str | Path) -> Tree:
    return parse_program(read_source(path))


def parse_program(source: str) -> Tree:
    return _parser.parse(source)
