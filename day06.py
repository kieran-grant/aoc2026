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


def create_coords(graph: dict[int, set[int]]) -> np.array:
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


def get_matching_offset(
    grid: np.array,
    expected_coords: dict[int, np.array],
) -> np.ndarray | None:
    offsets = [
        expected - get_coords_of(grid, node)
        for node, expected in expected_coords.items()
    ]

    if all(np.array_equal(offsets[0], offset) for offset in offsets[1:]):
        return offsets[0]

    return None


def part_2(
    graph: dict[int, set[int]],
    expected_coords: dict[int, np.array],
    target: int,
) -> np.array:
    original = create_coords(graph)

    for turns in range(4):
        rotated = np.rot90(original, turns)

        for candidate in (rotated, np.fliplr(rotated)):
            offset = get_matching_offset(candidate, expected_coords)
            if offset is not None:
                return get_coords_of(candidate, target) + offset

    raise ValueError("No solutions found!")


if __name__ == "__main__":
    sample_graph = create_graph(sample)
    print(f"part 1 (sample):", part_1(sample_graph))

    input_graph = create_graph(read_file("inputs/day06.txt"))
    print("part 1:", part_1(input_graph))

    # input_grid = eate_coordsreate_coordinates2(input_graph)
    sample_coords = {
        1: np.array([11, 20]),
        2: np.array([10, 22]),
        3: np.array([12, 20]),
    }

    print("part 2 (sample):", part_2(sample_graph, sample_coords, target=7))

    input_coords = {
        1: np.array([47, 30]),
        2: np.array([29, 59]),
        3: np.array([56, 35]),
    }
    print("part 2:", part_2(input_graph, input_coords, target=2026))
