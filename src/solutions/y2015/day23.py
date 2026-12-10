from dataclasses import dataclass

from library.parse import lines
from utils.decorators import benchmark

type Data = list[Instruction]


@dataclass
class Register:
    id: str
    value: float


@dataclass
class Instruction:
    op: str
    register: str
    offset: int = 0


def process_instruction(instruction: Instruction, a: Register, b: Register) -> int:
    register = a if instruction.register == "a" else b
    match instruction.op:
        case "hlf":
            register.value /= 2
        case "tpl":
            register.value *= 3
        case "inc":
            register.value += 1
        case "jmp":
            return instruction.offset
        case "jie":
            return instruction.offset if register.value % 2 == 0 else 1
        case "jio":
            return instruction.offset if register.value == 1 else 1
    return 1


@benchmark
def part_a(data: Data) -> float:
    index: int = 0
    a: Register = Register("a", 0)
    b: Register = Register("b", 0)
    while index < len(data):
        index += process_instruction(data[index], a, b)
    return b.value


@benchmark
def part_b(data: Data) -> float:
    index: int = 0
    a: Register = Register("a", 1)
    b: Register = Register("b", 0)
    while index < len(data):
        index += process_instruction(data[index], a, b)
    return b.value


@benchmark
def parse(data: str) -> Data:
    instructions: list[Instruction] = []
    for line in lines(data):
        op, *args = line.replace(",", "").split()
        match op:
            case "jmp":
                instructions.append(Instruction(op, "", int(args[0])))
            case "jie" | "jio":
                instructions.append(Instruction(op, args[0], int(args[1])))
            case _:
                instructions.append(Instruction(op, args[0]))
    return instructions


test_data_a = """inc a
jio a, +2
tpl a
inc a
"""

test_data_b = test_data_a
