from functools import partial
from collections.abc import Callable
from utils import read_file

sample = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def append(val: int, display: int) -> int:
    return display * 10 + val


def multiply(val: int, display: int) -> int:
    return display * val


def divide(val: int, display: int) -> int:
    return display // val


def replace(val1: str, val2: str, display: int) -> int:
    return int(str(display).replace(val1, val2))


def bksp(display: int) -> int:
    return display // 10


def oct_wrapper(display: int) -> int:
    return int(oct(display)[2:])


def parse_function(input: str) -> Callable[[int], int]:
    if input == "oct":
        return oct_wrapper
    elif input == "bksp":
        return bksp
    elif "->" in input:
        vals = input.split("->")
        return partial(replace, vals[0], vals[1])
    elif input.startswith("/"):
        val = input.lstrip("/")
        return partial(divide, int(val))
    elif input.startswith("*"):
        val = input.lstrip("*")
        return partial(multiply, int(val))
    else:
        return partial(append, int(input))


def parse(input: str):
    return [parse_function(part.lstrip("[").rstrip("]")) for part in input.split()]


def part_1(input: str):
    def search(
        display: int,
        seen: set[int],
        calculated: set[int],
        functions: list[Callable[[int], int]],
        current_depth: int,
        max_depth: int = 3,
    ):
        seen.add(display)

        if display in calculated:
            return

        if current_depth == max_depth:
            return

        # separately track calculated numbers,
        # in case we have seen them before, but only at max depth
        calculated.add(display)

        for f in functions:
            search(
                f(display), seen, calculated, functions, current_depth + 1, max_depth
            )

    functions = parse(input)
    seen = set()
    search(0, seen, set(), functions, current_depth=0, max_depth=3)

    return sum(seen)


if __name__ == "__main__":
    part_1_sample = part_1(sample)
    print(f"part 1 (sample): {part_1_sample}")

    input = read_file("inputs/day05.txt")
    part_1_input = part_1(input)
    print(f"part 1 (input): {part_1_input}")
