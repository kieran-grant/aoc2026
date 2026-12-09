from collections import defaultdict, deque
import pprint
from utils import read_file
from math import sqrt
import numpy as np
import copy
import sys

sample = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""


def create_graph(input: str) -> dict[int, set[int]]:
    graph = defaultdict(set)
    for line in input.splitlines():
        parts = line.split("-")
        fst = int(parts[0])
        links = [int(p) for p in parts[1].split(",")]
        for l in links:
            graph[fst].add(l)
            graph[l].add(fst)

    return graph


def get_least_connected(graph: dict[int, set[int]]) -> list[int]:
    smallest = min([len(x) for x in graph.values()])
    return [k for k, v in graph.items() if len(v) == smallest]


def remove_node(graph: dict[int, set[int]], node: int):
    for v in graph.values():
        if node in v:
            v.remove(node)

    del graph[node]


def remove_nodes(graph: dict[int, set[int]], nodes: list[int]):
    for n in nodes:
        remove_node(graph, n)


def part_1(graph: dict[int, set[int]]) -> int:
    graph = copy.deepcopy(graph)
    while len(graph) > 1:
        # at each iteration, remove all the least connected nodes
        # this should end up just leaving the central node
        nodes_to_remove = get_least_connected(graph)
        remove_nodes(graph, nodes_to_remove)

    return single(graph)


def single(object):
    if len(object) > 1:
        raise ValueError(f"Expected 1 element but got {len(object)}")

    return next(iter(object))


def get_adjacent_corners(graph: dict[int, set[int]]) -> tuple[int, int]:
    initial, *candidates = get_least_connected(graph)
    min_so_far = None
    min_so_far_cost = sys.maxsize

    for c in candidates:
        path = get_shortest_path(graph, initial, c)
        # print(f"inital: {initial}, candidate: {c}, path len: {len(path)}")
        if len(path) < min_so_far_cost:
            min_so_far = c
            min_so_far_cost = len(path)

    if min_so_far == None:
        raise ValueError("Couldn't find a min!")

    return (initial, min_so_far)


def get_shortest_path(graph: dict[int, set[int]], start: int, end: int) -> list[int]:
    # only search outer edges
    # print(f"graph before: {graph}")
    inner_nodes = [k for k, v in graph.items() if len(v) > 3]
    subgraph = copy.deepcopy(graph)

    remove_nodes(subgraph, inner_nodes)
    # print(f"subgraph after: {graph}")
    to_explore = deque([(start, [])])
    visited = set()

    while to_explore:
        # print(f"explore queue: {to_explore}")
        (curr, path) = to_explore.popleft()
        # print(f"Exploring {curr}, path so far: {path}")
        path.append(curr)

        if curr == end:
            return path

        visited.add(curr)

        neighbors = subgraph[curr]
        for n in neighbors:
            # print(f"Found neighbor: {n}")
            if n not in visited:
                # print(f"Adding {n} to explore...")
                to_explore.append((n, path.copy()))

    return []


def create_coordinates2(graph: dict[int, set[int]]) -> np.array:
    graph = copy.deepcopy(graph)
    target = len(graph)
    lens = int(sqrt(target))
    # print(lens)
    grid = np.zeros((lens, lens))

    # pick any corner as the starting point
    (start, end) = get_adjacent_corners(graph)
    direction = 1
    x = 0
    y = 0

    # while we still have nodes left to explore
    while True:
        # print(f"x: {x}, start: {start}, end: {end}")
        # calculate path between start and end
        path = get_shortest_path(graph, start, end)

        # for each step in path, add coordinate and increment
        # print(f"path length: {len(path)}")
        for p in path:
            # print(f"x: {x}, y: {y}, val: {p}")
            grid[x, y] = p
            y = y + direction

        # we went one over in the above loop, need to adjust
        y = y - direction

        # change direction
        direction = direction * -1

        # add 1 to x coord
        x = x + 1

        # neighbor of end is start
        # print(f"start: {start}, end: {end}, path: {path}")
        start_neighbors = graph[start]
        end_neighbors = graph[end]

        next_starts = end_neighbors.difference(path)
        next_ends = start_neighbors.difference(path)
        # print(f"start neighbors: {start_neighbors}, end neighbors: {end_neighbors}")
        # print(f"next start: {next_starts},  next end: {next_ends}")
        if len(next_starts) == 0 or len(next_ends) == 0:
            break

        start = single(next_starts)
        # print(f"next start: {start}")

        # neighbor of start is end
        end = single(next_ends)
        # print(f"next end: {end}")

        # remove path from graph
        remove_nodes(graph, path)

    return grid


def get_coords_of(grid: np.array, node: int) -> np.array:
    loc = np.where(grid == node)
    return np.array([loc[0][0], loc[1][0]])


def is_correct_arrangement(grid: np.array, offset: np.array) -> bool:
    loc_1 = np.array([47, 30]) - offset
    loc_2 = np.array([29, 59]) - offset
    loc_3 = np.array([56, 35]) - offset

    print(f"loc 1 is: {loc_1}")
    print(f"loc 2 is: {loc_2}")
    print(f"loc 3 is: {loc_3}")

    if np.any(loc_1 >= len(grid)) or np.any(loc_1 < 0):
        print(f"loc 1 is out of bounds")
        return False
    if np.any(loc_2 >= len(grid)) or np.any(loc_2 < 0):
        print(f"loc 2 is out of bounds")
        return False
    if np.any(loc_3 >= len(grid)) or np.any(loc_3 < 0):
        print(f"loc 3 is out of bounds")
        return False

    acc_1 = grid[tuple(loc_1)]
    print(f"found loc 1: {acc_1}")
    acc_2 = grid[tuple(loc_2)]
    print(f"found loc 2: {acc_2}")
    acc_3 = grid[tuple(loc_3)]
    print(f"found loc 3: {acc_3}")

    return acc_1 == 1 and acc_2 == 2 and acc_3 == 3


def get_translation(grid: np.array) -> tuple[int, int]:
    act = get_coords_of(grid, 1)
    exp = np.array([47, 30])

    print(f"Expected 1 to be at {exp}, but found it at {act}")
    print(f"Translation of ({exp - act})")

    return exp - act


def part_2(graph: dict[int, set[int]]) -> np.array:
    grid = create_coordinates2(graph)

    for _ in range(4):
        offset = get_translation(grid)
        if is_correct_arrangement(grid, offset):
            return get_coords_of(grid, 2026) + offset

        flipped = np.fliplr(grid)
        flipped_offset = get_translation(flipped)
        if is_correct_arrangement(flipped, flipped_offset):
            return get_coords_of(flipped, 2026) + flipped_offset

        grid = np.rot90(grid)

    raise ValueError("No solutions found!")


def is_correct_arrangement_sample(grid: np.array, offset: np.array) -> bool:
    loc_1 = np.array([11, 20]) - offset
    loc_2 = np.array([10, 22]) - offset
    loc_3 = np.array([12, 20]) - offset

    print(f"loc 1 is: {loc_1}")
    print(f"loc 2 is: {loc_2}")
    print(f"loc 3 is: {loc_3}")

    if np.any(loc_1 >= len(grid)) or np.any(loc_1 < 0):
        print(f"loc 1 is out of bounds")
        return False
    if np.any(loc_2 >= len(grid)) or np.any(loc_2 < 0):
        print(f"loc 2 is out of bounds")
        return False
    if np.any(loc_3 >= len(grid)) or np.any(loc_3 < 0):
        print(f"loc 3 is out of bounds")
        return False

    acc_1 = grid[tuple(loc_1)]
    print(f"found loc 1: {acc_1}")
    acc_2 = grid[tuple(loc_2)]
    print(f"found loc 2: {acc_2}")
    acc_3 = grid[tuple(loc_3)]
    print(f"found loc 3: {acc_3}")

    return acc_1 == 1 and acc_2 == 2 and acc_3 == 3


def get_translation_sample(grid: np.array) -> tuple[int, int]:
    act = get_coords_of(grid, 1)
    exp = np.array([11, 20])

    print(f"Expected 1 to be at {exp}, but found it at {act}")
    print(f"Translation of ({exp - act})")

    return exp - act


def part_2_sample(graph: dict[int, set[int]]) -> np.array:
    grid = create_coordinates2(graph)

    for _ in range(4):
        offset = get_translation_sample(grid)
        if is_correct_arrangement_sample(grid, offset):
            return get_coords_of(grid, 7) + offset

        flipped = np.fliplr(grid)
        flipped_offset = get_translation_sample(flipped)
        if is_correct_arrangement_sample(flipped, flipped_offset):
            return get_coords_of(flipped, 7) + flipped_offset

        grid = np.rot90(grid)

    raise ValueError("No solutions found!")


if __name__ == "__main__":
    sample_graph = create_graph(sample)
    print(part_1(sample_graph))

    input_graph = create_graph(read_file("inputs/day06.txt"))
    print(part_1(input_graph))

    # input_grid = create_coordinates2(input_graph)
    print(part_2_sample(sample_graph))
    print(part_2(input_graph))
