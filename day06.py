from collections import defaultdict
import pprint
from utils import read_file
from math import sqrt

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


def part_1(graph: dict[int, set[int]]) -> int:
    graph = graph.copy()
    while len(graph) > 1:
        # at each iteration, remove all the least connected nodes
        # this should end up just leaving the central node
        nodes_to_remove = get_least_connected(graph)
        for node in nodes_to_remove:
            remove_node(graph, node)

    return next(iter(graph))


def get_least_connected_neighbor(
    graph: dict[int, set[int]], neighbors: set[int]
) -> int:
    smallest = min([len(graph[x]) for x in neighbors])
    return [n for n in neighbors if len(graph[n]) == smallest][0]


def get_next_coord(
    curr_coord: tuple[int, int], limit: int, direction: int
) -> tuple[tuple[int, int], int]:
    (x, y) = curr_coord
    # we've reached the right edge and we're moving right, move up a row and turn around
    # we've reached the left edge and we're moving left, move up a row and turn around
    if (direction > 0 and y == limit - 1) or (direction < 0 and y == 0):
        return ((x + 1, y), direction * -1)

    return ((x, y + direction), direction)


def create_coordinates(graph: dict[int, set[int]]) -> dict[tuple[int, int], int]:
    graph = graph.copy()
    target = len(graph) - 1
    coords = {}
    limit = int(sqrt(len(graph)))

    # pick any corner as the starting point
    curr_node = get_least_connected(graph)[0]
    curr_coord = (0, 0)
    direction = 1

    # while we still have nodes left to explore
    while len(coords) < (target):
        # store this node at the current coordinate
        coords[curr_coord] = curr_node

        # get the current node's neighbors
        neighbors = graph[curr_node]
        # then delete the current node from the graph
        remove_node(graph, curr_node)

        # the next node is the least connected neighbor
        curr_node = get_least_connected_neighbor(graph, neighbors)
        # calculate the next coordinate and direction
        (curr_coord, direction) = get_next_coord(curr_coord, limit, direction)

    # store the last node
    coords[curr_coord] = curr_node

    return coords


def part_2(graph: dict[int, set[int]]) -> tuple[int, int]:
    """
    Okay, for part 2 I think we can do it with something like this:

    - At first, find the four corners using `get_least_connected`
    - We pick any corner, and pick it as (0,0).
        - We then choose one of the two adjacent vertices as (0,1)
        - At each step, choose the adjacent vertice with the fewest edges, numbering as we go
            - If it has 2 edges, its a corner and we need to turn around,
            i.e. add one row and flip direction (e.g. decrease)
            - We could actually make this easier by keeping track of the size of the sides of the graph
            i.e. the int(sqrt(len(graph)))
            - When we hit the limit we move to the next one and change direction
        - Then remove the current node before going again
        - In this way we will 'snake' through the graph creating a coordinate system:
            >>>>>>v
            v<<<<<<
            >>>>>>v
            <<<<<<<
        - We just need a rotation and reflection to generate all 8 arrangements of a 2d grid
            - original
            - rotate 90
            - rotate 180
            - rotate 270
            - flipped
            - flipped rotate 90
            - flipped rotate 180
            - flipped rotate 270

    """
    return (0, 0)


if __name__ == "__main__":
    sample_graph = create_graph(sample)
    print(part_1(sample_graph))

    input_graph = create_graph(read_file("inputs/day06.txt"))
    print(part_1(input_graph))

    coords = create_coordinates(create_graph(sample))
    pprint.pprint(coords)

    array = [[0 for _ in range(3)] for _ in range(3)]
    for (x, y), v in coords.items():
        array[x][y] = v
    for i in array:
        print(i)
