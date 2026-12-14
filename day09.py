from pprint import pprint
from enum import Enum
from functools import reduce
from math import sqrt
from utils import read_file

sample_1 = """...#..
......
F...F.
L..7..
......
...#.."""

sample_2 = """F-7
|#|
L-J"""

sample_3 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""

Grid = dict[tuple[int, int], str]

UD = "|"
LR = "-"
LD = "7"
LU = "J"
RU = "L"
RD = "F"
OBSTRUCTION = "#"
FREE = "."


class NeighbourState(Enum):
    INCOMING = 1
    BLOCKING = 2
    FREE = 3


LEFT = (0, -1)
RIGHT = (0, 1)
UP = (-1, 0)
DOWN = (1, 0)
DIRECTIONS = [LEFT, RIGHT, UP, DOWN]

incoming_trace_map: dict[tuple[int, int], set[str]] = {
    LEFT: {LR, RD, RU},
    RIGHT: {LR, LU, LD},
    UP: {UD, LD, RD},
    DOWN: {UD, LU, RU},
}

trace_cost: dict[str, int] = {
    OBSTRUCTION: 0,
    FREE: 0,
    UD: 2,
    LR: 3,
    RD: 5,
    LD: 7,
    LU: 13,
    RU: 11,
}


def move(curr_idx: tuple[int, int], direction: tuple[int, int]) -> tuple[int, int]:
    return (curr_idx[0] + direction[0], curr_idx[1] + direction[1])


def opposite_direction(direction: tuple[int, int]):
    if direction == RIGHT:
        return LEFT
    if direction == LEFT:
        return RIGHT
    if direction == UP:
        return DOWN
    if direction == DOWN:
        return UP

    raise ValueError(f"{direction} is not a valid direction")


def get_neighbor_state(neighbor: str, incoming_traces: set[str]) -> NeighbourState:
    if neighbor == OBSTRUCTION:
        return NeighbourState.BLOCKING

    if neighbor == FREE:
        return NeighbourState.FREE

    # if neighbor is one of the valid incoming trace, then it is connected
    if neighbor in incoming_traces:
        return NeighbourState.INCOMING

    # otherwise it's a different kind of trace, so we are blocked on that side
    return NeighbourState.BLOCKING


def get_valid_traces(grid: Grid, curr_idx: tuple[int, int]) -> set[str]:
    # print(f"curr_idx: {curr_idx}")
    valid = {UD, LR, LD, LU, RU, RD}
    for direction in DIRECTIONS:
        neighbor = grid.get(move(curr_idx, direction), OBSTRUCTION)
        state = get_neighbor_state(neighbor, incoming_trace_map[direction])
        # print(f"neighbor: {direction} - {neighbor}, state: {state}")
        match state:
            case NeighbourState.BLOCKING:
                # set difference with valid traces, given an input direction
                # e.g. with LEFT as a blocked direction, we know valid traces cannot be:
                # {LR, LD, RD}, which is exactly incoming_trace_map[RIGHT]
                valid = valid - incoming_trace_map[opposite_direction(direction)]
            case NeighbourState.INCOMING:
                # set intersection with valid traces, given an input direction
                # e.g. with LEFT as an incoming direction, we know valid traces are:
                # {LR, LD, RD}, which is exactly incoming_trace_map[RIGHT]
                valid = valid & incoming_trace_map[opposite_direction(direction)]

    return valid


def parse(input: str) -> Grid:
    # treat out of bounds as obstruction
    output = {}
    rows = input.splitlines()
    for row_idx, row in enumerate(rows):
        for col_idx, entry in enumerate(row):
            output[(row_idx, col_idx)] = entry

    return output


def fill_determined_traces(grid: Grid) -> Grid:
    grid = grid.copy()
    while True:
        to_check = {k: v for k, v in grid.items() if v == FREE}
        to_change = {}

        for curr_idx, entry in to_check.items():
            valid_traces = get_valid_traces(grid, curr_idx)
            if len(valid_traces) != 1:
                continue

            to_change[curr_idx] = next(iter(valid_traces))

        if len(to_change) == 0:
            return grid

        for k, v in to_change.items():
            grid[k] = v

    return grid


def pretty_pipe(input: str):
    return (
        input.replace(UD, "│")
        .replace(LR, "─")
        .replace(LD, "┐")
        .replace(LU, "┘")
        .replace(RU, "└")
        .replace(RD, "┌")
    )


def print_grid(grid: Grid):
    n = int(sqrt(len(grid)))
    for row in range(n):
        for col in range(n):
            print(pretty_pipe(grid[(row, col)]), end="")
        print()


def get_cost(
    curr_idx: tuple[int, int],
    curr: str,
):
    return trace_cost[curr] * (1 + curr_idx[0] + (curr_idx[1] * 1000))


def get_costs(grid: Grid):
    return reduce(
        lambda total, curr: total + get_cost(curr[0], curr[1]), grid.items(), 0
    )


def part_1(input: str):
    parsed = parse(input)
    filled = fill_determined_traces(parsed)

    print(f"======")
    print_grid(filled)
    print()
    # remaining = {x: y for x, y in filled.items() if y == FREE}
    # print(f"remaining: {len(remaining)}")

    # from collections import defaultdict
    # counts = defaultdict(int)
    # for k, v in remaining.items():
    #     traces = get_valid_traces(filled, k)
    #     counts[len(traces)] += 1
    #     if len(traces) > 2:
    #         print(k, traces)
    #
    # print(counts)

    return get_costs(filled)


if __name__ == "__main__":
    input = read_file("inputs/day09.txt")
    for i, sample in enumerate([sample_1, sample_2, sample_3]):
        print(f"part 1 (sample {i + 1}):", part_1(sample))

    print("part 1:", part_1(input))
