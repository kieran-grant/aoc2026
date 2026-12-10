from dataclasses import dataclass
from collections import deque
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


def get_path(graph: dict[str, Instruction], target: str) -> list[str]:
    path = []
    to_explore = deque([target])

    while to_explore:
        node = to_explore.popleft()
        path.append(node)

        next = graph[node]
        match next:
            # case Concrete():
            # print(f"concrete: {next}")
            case Relative(_, _, n):
                # print(f"concrete: {next}")
                to_explore.append(n)
            case Between(f, s):
                # print(f"between: {next}")
                to_explore.append(f)
                to_explore.append(s)

    return list(reversed(path))


def run_path(
    graph: dict[str, Instruction], path: list[str], target: str
) -> tuple[int, int]:
    resolved: dict[str, Concrete] = {}
    for curr in path:
        next = graph[curr]
        match next:
            case Concrete():
                resolved[curr] = next
            case Relative(x_delta, y_delta, n):
                # print(f"concrete: {next}")
                other = resolved[n]
                resolved[curr] = Concrete(x=other.x + x_delta, y=other.y + y_delta)

            case Between(f, s):
                # print(f"between: {next}")
                other_f = resolved[f]
                other_s = resolved[s]
                resolved[curr] = Concrete(
                    x=(other_f.x + other_s.x) // 2, y=(other_f.y + other_s.y) // 2
                )

    shovel: Concrete = resolved[target]
    return (shovel.x, shovel.y)


def part_1(input: str) -> tuple[int, int]:
    target = "SHOVEL"
    parsed = parse_input(input)
    path = get_path(parsed, target)
    return run_path(parsed, path, target)


def part_2(input: str) -> tuple[int, int]:
    target = "X"
    parsed = parse_input(input)
    path = get_path(parsed, target)
    return run_path(parsed, path, target)


if __name__ == "__main__":
    input = read_file("inputs/day07.txt")
    print("part 1 (sample): ", part_1(sample))
    print("part 1:", part_1(input))
