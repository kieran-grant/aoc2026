import numpy as np
from utils import read_file
from collections import deque, defaultdict
from typing import Callable
from functools import partial
from typing import TypeVar
from sys import maxsize
import heapq

sample = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

# regions = each block separated by new line
# subregion = single robot and shelter in their own mini maze
# @ = robot/start
# S = shelter/goal
# # = crystal/wall

T = TypeVar("T")

Subregion = dict[tuple[int, int], str]
# a region is a collection of subregions
Region = list[Subregion]

# === PARSING ===


def string_to_2d_array(input: str):
    return np.array([[j for j in i] for i in input.splitlines()])


def array_to_dict(arr) -> Subregion:
    return dict(
        ((j, i), str(arr[i][j])) for i in range(len(arr)) for j in range(len(arr[0]))
    )


def parse(input: str) -> list[Region]:
    output = []
    # each region is separated by a blank line
    regions = input.split("\n\n")
    for region in regions:
        # each region can be divided into subregions
        n_subregions = region.count("@")
        region_array = string_to_2d_array(region)
        subregions = [
            # split trailing #s and turn into dictionaries
            array_to_dict(subregion[:, :-1])
            # strip leading #s and divide into equal subregions
            for subregion in np.hsplit(region_array[1:-1, 1:], n_subregions)
        ]

        output.append(subregions)

    return output


def reconstruct_path(came_from: dict[T, T], current: T) -> list[T]:
    total_path = [current]
    while current in came_from:
        current = came_from[current]
        total_path.append(current)

    return total_path


LEFT = (0, -1)
RIGHT = (0, 1)
UP = (-1, 0)
DOWN = (1, 0)
DIRECTIONS = [LEFT, RIGHT, UP, DOWN]


def move(
    grid: Subregion, curr: tuple[int, int], dir: tuple[int, int]
) -> tuple[int, int]:
    return (curr[0] + dir[0], curr[1] + dir[1])


def get_neighbors(grid: Subregion, curr: tuple[int, int]) -> list[tuple[int, int]]:
    valid_neighbors = []
    for d in DIRECTIONS:
        n = move(grid, curr, d)
        if grid.get(n, "#") != "#":
            valid_neighbors.append(n)

    return valid_neighbors


def a_star(
    start: T, goal: T, h: Callable[[T], int], neighbor_fn: Callable[[T], list[T]]
) -> list[T]:
    """takes a grid and returns the shortest path from start to goal"""
    open_set = []
    heapq.heappush(open_set, (0, start))

    # for node n, came_from[n] is the node preceding it in the cheapest path
    came_from: dict[T, T] = {}

    # For node n, g_score[n]  is the currently known cost of cheapest path from start to n
    g_score: dict[T, int] = defaultdict(lambda: maxsize)
    g_score[start] = 0

    # For node n, g_score[n] := g_score + h(n).
    # f_score[n] represents best guess as to how cheap a path could be from start to finish if it goes through n
    f_score: dict[T, int] = defaultdict(lambda: maxsize)
    f_score[start] = h(start)

    # expanded = 0
    while open_set:
        queued_score, curr = heapq.heappop(open_set)
        # if we've already found something better, then ignore this
        if queued_score > f_score[curr]:
            continue

        if curr == goal:
            return reconstruct_path(came_from, curr)

        for neighbor in neighbor_fn(curr):
            # all edges are equal, d(curr, neighbor) = 1
            tentative_g_score = g_score[curr] + 1
            if tentative_g_score < g_score[neighbor]:
                # this path to neighbor is better than any previous one, record it
                came_from[neighbor] = curr
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + h(neighbor)

                heapq.heappush(open_set, (f_score[neighbor], neighbor))

    raise ValueError("No valid path found")


def get_start(grid: Subregion) -> tuple[int, int]:
    rev = {v: k for k, v in grid.items()}
    return rev["@"]


def get_end(grid: Subregion) -> tuple[int, int]:
    rev = {v: k for k, v in grid.items()}
    return rev["S"]


GroupOfPoints = tuple[tuple[int, int]]


def get_distances(grid: Subregion, end: tuple) -> dict[tuple[int, int], int]:
    distances = {end: 0}
    queue = deque([end])

    while queue:
        curr = queue.popleft()
        for neighbor in get_neighbors(grid, curr):
            if neighbor not in distances:
                distances[neighbor] = distances[curr] + 1
                queue.append(neighbor)

    return distances


def maze_distance_multi(
    distances: list[dict[tuple[int, int], int]], currs: GroupOfPoints
) -> int:
    return max(distance[curr] for distance, curr in zip(distances, currs))


def neighbor_multi(
    subregions: list[Subregion], currs: GroupOfPoints
) -> list[GroupOfPoints]:
    all_neighbors = []
    sub_region_pairs = list(zip(subregions, currs))

    for d in DIRECTIONS:
        moves = []
        for sub_region, curr in sub_region_pairs:
            n = move(sub_region, curr, d)

            # if neighbor is a wall, then stay where you are
            if sub_region.get(n, "#") == "#":
                moves.append(curr)
            # otherwise we can move there
            else:
                moves.append(n)

        neighbor = tuple(moves)
        # if any robot actually moved
        if neighbor != currs:
            all_neighbors.append(neighbor)

    return all_neighbors


def part_1(input: str) -> int:
    parsed = parse(input)
    total = 1
    for i, region in enumerate(parsed):
        sub_total = 0
        for j, subregion in enumerate(region):
            start = get_start(subregion)
            end = get_end(subregion)
            distances = get_distances(subregion, end)
            h = lambda x: distances[x]
            neighbor_fn = partial(get_neighbors, subregion)
            path = a_star(start, end, h, neighbor_fn)

            sub_total += len(path) - 1

        total *= sub_total

    return total


def part_2(input: str) -> int:
    parsed = parse(input)
    total = 1
    for i, region in enumerate(parsed):
        starts = []
        ends = []
        for j, subregion in enumerate(region):
            starts.append(get_start(subregion))
            ends.append(get_end(subregion))

        starts = tuple(starts)
        ends = tuple(ends)
        distances = [
            get_distances(subregion, end) for subregion, end in zip(region, ends)
        ]

        h = partial(maze_distance_multi, distances)
        neighbor_fn = partial(neighbor_multi, region)

        path = a_star(tuple(starts), tuple(ends), h, neighbor_fn)
        total *= len(path) - 1

    return total


if __name__ == "__main__":
    input = read_file("inputs/day10.txt")
    print("part 1 (sample):", part_1(sample))
    print("part 1:", part_1(input))
    print("part 2 (sample):", part_2(sample))
    print("part 2:", part_2(input))
