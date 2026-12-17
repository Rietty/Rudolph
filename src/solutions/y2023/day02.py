from math import prod

from library.parse import key_values, split_by
from utils.decorators import benchmark

type Draw = dict[str, int]
type Data = dict[int, list[Draw]]

Bag = {"red": 12, "green": 13, "blue": 14}


def draw(text: str) -> Draw:
    pairs = (cube.split() for cube in text.split(","))
    return {color: int(count) for count, color in pairs}


@benchmark
def part_a(data: Data) -> int:
    return sum(
        game
        for game, draws in data.items()
        if all(n <= Bag[color] for d in draws for color, n in d.items())
    )


@benchmark
def part_b(data: Data) -> int:
    return sum(
        prod(max(d.get(color, 0) for d in draws) for color in Bag)
        for draws in data.values()
    )


@benchmark
def parse(data: str) -> Data:
    games = key_values(": ", lambda k: int(k.split()[1]), split_by(";", draw))
    return games(data)


test_data_a = """Game 1: 3 blue, 4 red; 1 red, 2 green, 6 blue; 2 green
Game 2: 1 blue, 2 green; 3 green, 4 blue, 1 red; 1 green, 1 blue
Game 3: 8 green, 6 blue, 20 red; 5 blue, 4 red, 13 green; 5 green, 1 red
Game 4: 1 green, 3 red, 6 blue; 3 green, 6 red; 3 green, 15 blue, 14 red
Game 5: 6 red, 1 blue, 3 green; 2 blue, 1 red, 2 green
"""

test_data_b = test_data_a
