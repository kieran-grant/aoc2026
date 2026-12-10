from dataclasses import dataclass
from utils import read_file
from z3 import Real, Solver, unsat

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


def solver(parsed: list[tuple[str, Instruction]], target: str) -> tuple[int, int]:
    solver = Solver()
    coordinates = {}

    def coords(node: str) -> tuple[Real, Real]:
        if node not in coordinates:
            coordinates[node] = (Real(f"{node}_x"), Real(f"{node}_y"))

        return coordinates[node]

    for node, instruction in parsed:
        x, y = coords(node)

        match instruction:
            case Concrete(cx, cy):
                solver.add(x == cx, y == cy)
            case Relative(dx, dy, other):
                ox, oy = coords(other)
                solver.add(x == ox + dx, y == oy + dy)
            case Between(f, s):
                fx, fy = coords(f)
                sx, sy = coords(s)
                solver.add(2 * x == (fx + sx), 2 * y == (fy + sy))

    result = solver.check()
    if result == unsat:
        raise ValueError("Instructions are inconsistent")

    x, y = coords(target)
    model = solver.model()
    answer = (
        model.eval(x, model_completion=True).as_long(),
        model.eval(y, model_completion=True).as_long(),
    )

    return answer


def part_1(input: str) -> tuple[int, int]:
    parsed = [parse_line(line) for line in input.splitlines()]
    return solver(parsed, "SHOVEL")


def part_2(input: str) -> tuple[int, int]:
    parsed = [parse_line(line) for line in input.splitlines()]
    return solver(parsed, "X")


if __name__ == "__main__":
    input = read_file("inputs/day07.txt")
    print("part 1 (sample): ", part_1(sample))
    print("part 1:", part_1(input))
    print("part 2:", part_2(input))
