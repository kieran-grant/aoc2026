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


def get_free_neighbors(grid: Grid, changes: Grid) -> Grid:
    to_check = {}
    for curr_idx in changes:
        for direction in DIRECTIONS:
            neighbor_idx = move(curr_idx, direction)
            if grid.get(neighbor_idx, OBSTRUCTION) == FREE:
                to_check[neighbor_idx] = FREE

    return to_check


def get_determined_changes(grid: Grid, changes: Grid | None = None) -> Grid:
    if changes is None:
        to_check = {k: v for k, v in grid.items() if v == FREE}
    else:
        # only check neighbors of changes, rather than whole grid
        to_check = get_free_neighbors(grid, changes)

    to_change = {}

    for curr_idx, entry in to_check.items():
        valid_traces = get_valid_traces(grid, curr_idx)

        if len(valid_traces) != 1:
            continue

        to_change[curr_idx] = next(iter(valid_traces))

    return to_change


def fill_determined_traces(
    grid: Grid, changes: Grid | None = None
) -> tuple[Grid, Grid]:
    grid = grid.copy()
    all_changes = {}
    while True:
        to_change = get_determined_changes(grid, changes)

        if len(to_change) == 0:
            return (grid, all_changes)

        grid.update(to_change)
        all_changes.update(to_change)
        changes = to_change

    return (grid, all_changes)


def get_final_loop_len(grid: Grid) -> int:
    return len([x for x in grid.values() if x != OBSTRUCTION])


def fill_undetermined_traces(grid: Grid) -> Grid:
    grid = grid.copy()
    final_loop_len = get_final_loop_len(grid)

    while True:
        to_check = {k: v for k, v in grid.items() if v == FREE}
        # print(f"remaining: {len(to_check)}")
        to_change = {}

        for curr_idx, entry in to_check.items():
            valid_traces = get_valid_traces(grid, curr_idx)
            # print(f"idx: {curr_idx}, traces: {valid_traces}")

            # we want to loop over each of the valid traces and try adding it to the graph
            to_remove: set[str] = set()
            for trace in valid_traces:
                # print(f"trying {trace}...")
                temp_grid = grid.copy()
                temp_grid[curr_idx] = trace

                # we then need to see if it creates any more changes
                (temp_grid, changes) = fill_determined_traces(
                    temp_grid, {curr_idx: trace}
                )
                # print(f"trace added {len(changes)} changes")

                for change in changes:
                    # print(f"checking change: {change}...")
                    # if so, we need to check if those create a loop
                    (causes_loop, loop_length) = is_loop(temp_grid, change)
                    # print(f"causes loop: {causes_loop}, loop length: {loop_length}")
                    if causes_loop and loop_length < final_loop_len:
                        # if any do, we can disregard it from valid_traces
                        # and skip any other change checks
                        to_remove.add(trace)
                        break

            valid_traces = valid_traces.difference(to_remove)

            # if this leaves 1 choice then we can safely add that to our grid
            if len(valid_traces) != 1:
                continue

            to_add = next(iter(valid_traces))
            # print(f"Found a new solution! ")
            # otherwise, we don't have enough information and we need to move on
            to_change[curr_idx] = to_add

        if len(to_change) == 0:
            return grid

        grid.update(to_change)
        (grid, _) = fill_determined_traces(grid, to_change)

        # print(f"======")
        # print_grid(grid)
        # print()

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


# loopup from current direction you're moving and the current node your on
# returns your new direction
# TODO: there is probably a more clever way of doing this, but this will do for now
direction_lookup: dict[tuple[tuple[int, int], str], tuple[int, int]] = {
    (LEFT, RU): UP,
    (LEFT, RD): DOWN,
    (LEFT, LR): LEFT,
    (RIGHT, LU): UP,
    (RIGHT, LD): DOWN,
    (RIGHT, LR): RIGHT,
    (UP, LD): LEFT,
    (UP, RD): RIGHT,
    (UP, UD): UP,
    (DOWN, RU): RIGHT,
    (DOWN, LU): LEFT,
    (DOWN, UD): DOWN,
}

# make a best guess at where to set initial direction to go 'clockwise'
start_direction_lookup: dict[str, tuple[int, int]] = {
    RU: LEFT,
    LU: DOWN,
    UD: DOWN,
    LR: RIGHT,
    LD: RIGHT,
    RD: UP,
}


def is_loop(grid: Grid, start_idx: tuple[int, int]) -> tuple[bool, int]:
    curr_idx = start_idx
    path_len = 0
    direction = None

    while True:
        curr = grid[curr_idx]
        # if current node is not a trace,
        # then we are not a loop
        if curr in {OBSTRUCTION, FREE}:
            return (False, 0)

        # if this is the first move, make a guess at a direction
        # it doesn't really matter as long as it's valid
        if direction is None:
            direction = start_direction_lookup[curr]

        # otherwise, follow the trace
        direction = direction_lookup[(direction, curr)]
        curr_idx = move(curr_idx, direction)
        path_len += 1

        if curr_idx == start_idx:
            return (True, path_len)


def part_1(input: str):
    parsed = parse(input)

    (filled, _) = fill_determined_traces(parsed)

    # print(f"======")
    # print_grid(filled)
    # print()

    return get_costs(filled)


def part_2(input: str):
    parsed = parse(input)

    # print(f"======")
    # print_grid(parsed)
    # print()

    (filled, _) = fill_determined_traces(parsed)

    # print(f"======")
    # print_grid(filled)
    # print()

    filled2 = fill_undetermined_traces(filled)

    # print(f"======")
    # print_grid(filled2)
    # print()

    return get_costs(filled2)


if __name__ == "__main__":
    input = read_file("inputs/day09.txt")
    for i, sample in enumerate([sample_1, sample_2, sample_3]):
        print(f"part 1 (sample {i + 1}):", part_1(sample))

    print("part 1:", part_1(input))

    for i, sample in enumerate([sample_1, sample_2, sample_3]):
        print(f"part 2 (sample {i + 1}):", part_2(sample))

    print("part 2:", part_2(input))
