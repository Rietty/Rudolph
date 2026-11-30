import random
from collections import defaultdict

from utils.decorators import benchmark


def all_replacements(molecule: str, mapping: dict[str, list[str]]) -> set[str]:
    results: set[str] = set()

    for key, values in mapping.items():
        start = 0
        while (idx := molecule.find(key, start)) != -1:
            for value in values:
                new_molecule = molecule[:idx] + value + molecule[idx + len(key) :]
                results.add(new_molecule)
            start = idx + 1

    return results


def fewest_steps(target: str, mapping: dict[str, list[str]]) -> int:
    rules = [(k, v) for k, values in mapping.items() for v in values]

    while True:
        molecule = target
        steps = 0
        rules_order = rules[:]
        random.shuffle(rules_order)

        while molecule != "e":
            for key, value in rules_order:
                if value in molecule:
                    molecule = molecule.replace(value, key, 1)
                    steps += 1
                    break
            else:
                break

        if molecule == "e":
            return steps


@benchmark
def part_a(data: tuple[dict[str, list[str]], str]) -> int:
    mapping, target = data
    return len(all_replacements(target, mapping))


@benchmark
def part_b(data: tuple[dict[str, list[str]], str]) -> int:
    mapping, target = data
    return fewest_steps(target, mapping)


@benchmark
def parse(data: str) -> tuple[dict[str, list[str]], str]:
    rules, target = data.strip().split("\n\n")
    mapping: defaultdict[str, list[str]] = defaultdict(list)
    for line in rules.splitlines():
        src, dst = line.split(" => ")
        mapping[src].append(dst)
    return mapping, target


test_data_a = """H => HO
H => OH
O => HH

HOH
"""

test_data_b = test_data_a
