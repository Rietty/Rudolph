# Small composable parsers for puzzle input.
# Most helpers either parse text directly (ints, lines) or build a parser from
# other parsers (lines_of, pair, table), so they can be nested freely.
import re
from collections.abc import Callable
from functools import reduce
from typing import Any

from library.constants import FloatPattern, IntPattern, UintPattern
from library.grid import Grid

# A parser turns a piece of text into a value.
type Parser[T] = Callable[[str], T]


def compose(*fns: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Chain functions left to right, so compose(f, g)(x) == g(f(x)).

    Args:
        *fns (Callable[[Any], Any]): Functions to apply in order.

    Returns:
        Callable[[Any], Any]: A function that feeds its input through every fn.
    """
    return lambda x: reduce(lambda acc, f: f(acc), fns, x)


def ints(text: str) -> list[int]:
    """Every signed integer in the text, in order.

    Args:
        text (str): Text to scan.

    Returns:
        list[int]: The integers found.
    """
    return [*map(int, IntPattern.findall(text))]


def uints(text: str) -> list[int]:
    """Every unsigned integer in the text, so '-' is treated as a separator.

    Args:
        text (str): Text to scan.

    Returns:
        list[int]: The non-negative integers found.
    """
    return [*map(int, UintPattern.findall(text))]


def floats(text: str) -> list[float]:
    """Every signed integer or decimal number in the text.

    Args:
        text (str): Text to scan.

    Returns:
        list[float]: The numbers found.
    """
    return [*map(float, FloatPattern.findall(text))]


def words(text: str) -> list[str]:
    """Split on any run of whitespace.

    Args:
        text (str): Text to split.

    Returns:
        list[str]: The non-empty words.
    """
    return text.split()


def lines(text: str) -> list[str]:
    """Split into lines, ignoring blank lines at the start and end.

    Args:
        text (str): Text to split.

    Returns:
        list[str]: The lines, without line endings.
    """
    return text.strip("\n").splitlines()


def paragraphs(text: str) -> list[str]:
    """Split into blocks separated by a blank line.

    Args:
        text (str): Text to split.

    Returns:
        list[str]: The blocks, each possibly spanning several lines.
    """
    return text.strip("\n").split("\n\n")


def lines_of[T](parser: Parser[T]) -> Parser[list[T]]:
    """Parser that applies a parser to every line.

    Args:
        parser (Parser[T]): Parser for a single line.

    Returns:
        Parser[list[T]]: Parser producing one value per line.
    """
    return lambda text: [*map(parser, lines(text))]


def blocks_of[T](parser: Parser[T]) -> Parser[list[T]]:
    """Parser that applies a parser to every blank-line-separated block.

    Args:
        parser (Parser[T]): Parser for a single block.

    Returns:
        Parser[list[T]]: Parser producing one value per block.
    """
    return lambda text: [*map(parser, paragraphs(text))]


def split_by[T](sep: str, parser: Parser[T] = str) -> Parser[list[T]]:
    """Parser that splits on a separator and parses every part.

    Args:
        sep (str): Separator between parts.
        parser (Parser[T], optional): Parser for each part. Defaults to str.

    Returns:
        Parser[list[T]]: Parser producing one value per part.
    """
    return lambda text: [*map(parser, text.strip().split(sep))]


def pair[A, B](
    sep: str, left: Parser[A] = str, right: Parser[B] = str
) -> Parser[tuple[A, B]]:
    """Parser that splits at the first sep and parses each side separately.

    Args:
        sep (str): Separator between the two halves.
        left (Parser[A], optional): Parser for the text before sep. Defaults to str.
        right (Parser[B], optional): Parser for the text after sep. Defaults to str.

    Returns:
        Parser[tuple[A, B]]: Parser producing (left value, right value).
    """

    def parse(text: str) -> tuple[A, B]:
        """Split text at the first separator and parse both halves.

        Args:
            text (str): Text to split.

        Returns:
            tuple[A, B]: The parsed left and right halves.
        """
        a, b = text.split(sep, 1)
        return left(a), right(b)

    return parse


def pattern(regex: str, *converters: Parser[Any]) -> Parser[tuple[Any, ...]]:
    """Parser that searches for a regex and converts each capture group.

    Args:
        regex (str): Pattern with one capture group per value.
        *converters (Parser[Any]): One converter per group. Defaults to keeping every group as a string.

    Returns:
        Parser[tuple[Any, ...]]: Parser producing the converted groups. Raises ValueError on no match.
    """
    compiled = re.compile(regex)

    def parse(text: str) -> tuple[Any, ...]:
        """Search text for the pattern and convert its groups.

        Args:
            text (str): Text to search.

        Returns:
            tuple[Any, ...]: The converted capture groups.

        Raises:
            ValueError: If the pattern does not match.
        """
        match = compiled.search(text)
        if match is None:
            raise ValueError(f"{regex!r} does not match {text!r}")
        groups = match.groups()
        if not converters:
            return groups
        return tuple(conv(g) for conv, g in zip(converters, groups))

    return parse


def key_values[K, V](
    sep: str = ": ", key: Parser[K] = str, value: Parser[V] = str
) -> Parser[dict[K, V]]:
    """Parser for one 'key<sep>value' per line, producing a dict.

    Args:
        sep (str, optional): Separator between key and value. Defaults to ": ".
        key (Parser[K], optional): Parser for keys. Defaults to str.
        value (Parser[V], optional): Parser for values. Defaults to str.

    Returns:
        Parser[dict[K, V]]: Parser producing a dict, later lines overriding earlier ones.
    """
    return lambda text: dict(lines_of(pair(sep, key, value))(text))


def table[T](conv: Parser[T] = int, sep: str | None = None) -> Parser[list[list[T]]]:
    """Parser for rows of separated values.

    Args:
        conv (Parser[T], optional): Parser for each value. Defaults to int.
        sep (str | None, optional): Separator between values. Defaults to any whitespace.

    Returns:
        Parser[list[list[T]]]: Parser producing one list per line.
    """
    return lambda text: [[*map(conv, line.split(sep))] for line in lines(text)]


def columns[T](
    conv: Parser[T] = int, sep: str | None = None
) -> Parser[list[tuple[T, ...]]]:
    """Parser like table but transposed.

    Args:
        conv (Parser[T], optional): Parser for each value. Defaults to int.
        sep (str | None, optional): Separator between values. Defaults to any whitespace.

    Returns:
        Parser[list[tuple[T, ...]]]: Parser producing one tuple per column.
    """
    return lambda text: [*zip(*table(conv, sep)(text))]


def grid_of[T](conv: Parser[T] = str) -> Parser[Grid[T]]:
    """Parser for a character grid.

    Args:
        conv (Parser[T], optional): Parser for each character. Defaults to str.

    Returns:
        Parser[Grid[T]]: Parser producing a Grid with one row per line.
    """
    return lambda text: Grid([[*map(conv, line)] for line in lines(text)])


def positions(char: str) -> Parser[set[tuple[int, int]]]:
    """Parser for where a character occurs in a character grid.

    Args:
        char (str): Character to look for.

    Returns:
        Parser[set[tuple[int, int]]]: Parser producing the (row, col) of every occurrence.
    """
    return lambda text: {
        (r, c)
        for r, line in enumerate(lines(text))
        for c, ch in enumerate(line)
        if ch == char
    }


def chars(text: str) -> list[str]:
    """Every character after stripping surrounding whitespace.

    Args:
        text (str): Text to split.

    Returns:
        list[str]: One string per character.
    """
    return [*text.strip()]


def digits(text: str) -> list[int]:
    """Every character as a single digit, after stripping surrounding whitespace.

    Args:
        text (str): Text made of digits.

    Returns:
        list[int]: One integer per character.
    """
    return [*map(int, text.strip())]


# Ready-made parsers for the most common input shapes.
int_lines = lines_of(int)  # One integer per line.
int_rows = lines_of(ints)  # All integers on each line.
int_table = table(int)  # Whitespace-separated integer table.
char_grid = grid_of()  # Grid of characters.
digit_grid = grid_of(int)  # Grid of single digits.
