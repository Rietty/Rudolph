from dataclasses import dataclass

from library.parse import ints, lines, pair
from utils.decorators import benchmark

type Data = list[Sue]


@dataclass
class Sue:
    id: int
    properties: dict[str, int]


TARGET = {
    "children": 3,
    "cats": 7,
    "samoyeds": 2,
    "pomeranians": 3,
    "akitas": 0,
    "vizslas": 0,
    "goldfish": 5,
    "trees": 3,
    "cars": 2,
    "perfumes": 1,
}

GREATER_THAN = {"cats", "trees"}
FEWER_THAN = {"pomeranians", "goldfish"}


def matches(sue: Sue, target: dict[str, int]) -> bool:
    return all(target[key] == value for key, value in sue.properties.items())


def matches_with_restraints(sue: Sue, target: dict[str, int]) -> bool:
    return all(
        value > target[key]
        if key in GREATER_THAN
        else value < target[key]
        if key in FEWER_THAN
        else value == target[key]
        for key, value in sue.properties.items()
    )


@benchmark
def part_a(data: Data) -> int:
    match = next((s for s in data if matches(s, TARGET)), None)
    return match.id if match is not None else 0


@benchmark
def part_b(data: Data) -> int:
    match = next((s for s in data if matches_with_restraints(s, TARGET)), None)
    return match.id if match is not None else 0


@benchmark
def parse(data: str) -> Data:
    attribute = pair(": ", str, int)
    sues: list[Sue] = []
    for line in lines(data):
        header, _, rest = line.partition(": ")
        attrs = dict(map(attribute, rest.split(", ")))
        sues.append(Sue(id=ints(header)[0], properties=attrs))
    return sues


test_data_a = """Sue 1: cars: 9, akitas: 3, goldfish: 0
"""

test_data_b = test_data_a
