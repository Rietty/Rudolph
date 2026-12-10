import json
from collections.abc import Iterator
from typing import Any

from utils.decorators import benchmark

type Data = Any


def find_numbers(obj: Any, bad_value: str = "") -> Iterator[Any]:
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield obj
    elif isinstance(obj, dict):
        if bad_value in obj.values() and bad_value:
            return
        for v in obj.values():
            yield from find_numbers(v, bad_value)
    elif isinstance(obj, list):
        for v in obj:
            yield from find_numbers(v, bad_value)


@benchmark
def part_a(data: Data) -> int:
    return sum(find_numbers(data))


@benchmark
def part_b(data: Data) -> int:
    return sum(find_numbers(data, "red"))


@benchmark
def parse(data: str) -> Data:
    return json.loads(data)


test_data_a = """{"a":2,"b":4}
"""

test_data_b = test_data_a
