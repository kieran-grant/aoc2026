from dataclasses import dataclass
from pprint import pprint
from utils import read_file

sample = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""


@dataclass
class Concrete:
    x: int
    y: int


@dataclass
class Relative:
    x_delta: int
    y_delta: int
    node: str


@dataclass
class Between:
    first_node: str
    second_node: str


Instruction = Concrete | Relative | Between


def hard_split(input: str, sep: str) -> tuple[str, str]:
    split = input.split(sep, maxsplit=1)
    return (split[0], split[1])


def parse_instruction(instruction: str) -> Instruction:
    if instruction.startswith("at"):
        trimmed = instruction.lstrip("at ")
        (x_part, y_part) = hard_split(trimmed, ",")
        return Concrete(int(x_part), int(y_part))

    if instruction.startswith("between"):
        trimmed = instruction.lstrip("between ")
        (l_node, r_node) = hard_split(trimmed, " and ")
        return Between(str(l_node), str(r_node))

    if " from " in instruction:
        (delta_part, node_part) = hard_split(instruction, " from ")
        (x_delta, y_delta) = hard_split(delta_part, ",")
        return Relative(x_delta=int(x_delta), y_delta=int(y_delta), node=str(node_part))

    raise ValueError(f"Cannot parse instruction: {instruction}")


def parse_line(line: str) -> tuple[str, Instruction]:
    (node_part, instruction_part) = hard_split(line, " is ")
    instruction = parse_instruction(instruction_part.strip())
    return (node_part.strip(), instruction)


def parse_input(input: str) -> dict[str, Instruction]:
    parsed = [parse_line(line) for line in input.splitlines()]
    return {p[0]: p[1] for p in parsed}


if __name__ == "__main__":
    pprint(parse_input(sample))
    # pprint(parse_input(read_file("inputs/day07.txt")))
