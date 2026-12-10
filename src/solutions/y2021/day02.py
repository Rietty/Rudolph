from dataclasses import dataclass

from library.parse import lines_of, pair
from utils.decorators import benchmark

type Data = list[Command]


@dataclass
class Command:
    dir: str
    dist: int


@benchmark
def part_a(data: Data) -> int:
    horizontal = 0
    depth = 0
    for command in data:
        if command.dir == "forward":
            horizontal += command.dist
        elif command.dir == "down":
            depth += command.dist
        elif command.dir == "up":
            depth -= command.dist
    return horizontal * depth


@benchmark
def part_b(data: Data) -> int:
    horizontal = 0
    depth = 0
    aim = 0
    for command in data:
        if command.dir == "forward":
            horizontal += command.dist
            depth += aim * command.dist
        elif command.dir == "down":
            aim += command.dist
        elif command.dir == "up":
            aim -= command.dist
    return horizontal * depth


@benchmark
def parse(data: str) -> Data:
    return [Command(d, n) for d, n in lines_of(pair(" ", str, int))(data)]


test_data_a = """forward 5
down 5
forward 8
up 3
down 8
forward 2
"""

test_data_b = test_data_a
