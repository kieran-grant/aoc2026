from collections import defaultdict
import pprint
from utils import read_file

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


def get_middle(graph: dict[int, set[int]]) -> int:
    graph = graph.copy()
    while len(graph) > 1:
        # at each iteration, remove all the least connected nodes
        # this should end up just leaving the central node
        nodes_to_remove = get_least_connected(graph)
        for node in nodes_to_remove:
            remove_node(graph, node)

    return next(iter(graph))


if __name__ == "__main__":
    sample_graph = create_graph(sample)
    pprint.pprint(sample_graph)
    print(get_middle(sample_graph))

    input_graph = create_graph(read_file("inputs/day06.txt"))
    pprint.pprint(input_graph)
    print(get_middle(input_graph))
