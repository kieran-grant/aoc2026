from functools import partial
from collections.abc import Callable
from collections import deque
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
    # depth-first search
    def dfs(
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
            dfs(f(display), seen, calculated, functions, current_depth + 1, max_depth)

    functions = parse(input)
    seen = set()
    dfs(0, seen, set(), functions, current_depth=0, max_depth=3)

    return sum(seen)


def part_2(input: str):
    functions = parse(input)

    # breadth-first search
    queue = deque()
    queue.append(0)
    seen = set()

    while queue:
        display = queue.popleft()
        if display > 9999:
            continue

        if display in seen:
            continue

        seen.add(display)

        for f in functions:
            queue.append(f(display))

    return sum(seen)


if __name__ == "__main__":
    input = read_file("inputs/day05.txt")

    print(f"part 1 (sample): {part_1(sample)}")
    print(f"part 1: {part_1(input)}")

    print(f"part 2 (sample): {part_2(sample)}")
    print(f"part 2: {part_2(input)}")
