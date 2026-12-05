import re
from collections.abc import Callable
from functools import reduce
from typing import Any

from library.constants import IntPattern
from library.grid import Grid

type Parser[T] = Callable[[str], T]


def compose(*fns: Callable[[Any], Any]) -> Callable[[Any], Any]:
    return lambda x: reduce(lambda acc, f: f(acc), fns, x)


def ints(text: str) -> list[int]:
    return [*map(int, IntPattern.findall(text))]


def uints(text: str) -> list[int]:
    return [*map(int, re.findall(r"\d+", text))]


def floats(text: str) -> list[float]:
    return [*map(float, re.findall(r"-?\d+(?:\.\d+)?", text))]


def words(text: str) -> list[str]:
    return text.split()


def lines(text: str) -> list[str]:
    return text.strip("\n").splitlines()


def paragraphs(text: str) -> list[str]:
    return text.strip("\n").split("\n\n")


def lines_of[T](parser: Parser[T]) -> Parser[list[T]]:
    return lambda text: [parser(line) for line in lines(text)]


def blocks_of[T](parser: Parser[T]) -> Parser[list[T]]:
    return lambda text: [parser(block) for block in paragraphs(text)]


def split_by[T](sep: str, parser: Parser[T] = str) -> Parser[list[T]]:
    return lambda text: [parser(part) for part in text.strip().split(sep)]


def pair[A, B](
    sep: str, left: Parser[A] = str, right: Parser[B] = str
) -> Parser[tuple[A, B]]:
    def parse(text: str) -> tuple[A, B]:
        a, b = text.split(sep, 1)
        return left(a), right(b)

    return parse


def pattern(regex: str, *converters: Parser[Any]) -> Parser[tuple[Any, ...]]:
    compiled = re.compile(regex)

    def parse(text: str) -> tuple[Any, ...]:
        match = compiled.search(text)
        if match is None:
            raise ValueError(f"{regex!r} does not match {text!r}")
        groups = match.groups()
        return tuple(
            conv(g) for conv, g in zip(converters or (str,) * len(groups), groups)
        )

    return parse


def key_values[K, V](
    sep: str = ": ", key: Parser[K] = str, value: Parser[V] = str
) -> Parser[dict[K, V]]:
    return lambda text: dict(lines_of(pair(sep, key, value))(text))


def table[T](conv: Parser[T] = int, sep: str | None = None) -> Parser[list[list[T]]]:
    return lambda text: [[conv(x) for x in line.split(sep)] for line in lines(text)]


def columns[T](
    conv: Parser[T] = int, sep: str | None = None
) -> Parser[list[tuple[T, ...]]]:
    return lambda text: [*zip(*table(conv, sep)(text))]


def grid_of[T](conv: Parser[T] = str) -> Parser[Grid[T]]:
    return lambda text: Grid([[conv(c) for c in line] for line in lines(text)])


def positions(char: str) -> Parser[set[tuple[int, int]]]:
    return lambda text: grid_of()(text).find_all(char)


def chars(text: str) -> list[str]:
    return [*text.strip()]


def digits(text: str) -> list[int]:
    return [*map(int, text.strip())]


int_lines = lines_of(int)
int_rows = lines_of(ints)
int_table = table(int)
char_grid = grid_of()
digit_grid = grid_of(int)
