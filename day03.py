from functools import reduce
from utils import read_file

samples = {
    """#...#
.....
.....
.....
#...#""": 1,
    """.#..#
.....
.....
.#..#
.....""": 1,
    """.....
.....
.##..
.##..
.....""": 1,
    """#.###
.##.#
##.##
.#.#.
.##.#""": 1,
    """#..#
.##.
.##.
#..#""": 2,
    """#...#
.....
..#.#
.....
#.#.#""": 2,
    """#...#..
.......
..#...#
.......
#...#..
.......
..#...#""": 2,
    """.##..
.##.#
.....
#.##.
..##.""": 2,
    """#.#.#
.....
#.#.#
.....
#.#.#""": 5,
    """#####
#####
#####
#####
#####""": 30,
}


def create_map(input: str) -> dict[tuple[int, int], str]:
    return {
        (row, col): char
        for row, line in enumerate(input.splitlines())
        for col, char in enumerate(line)
    }


def get_corners(x: int, y: int, size: int, offset: int = 0) -> list[tuple[int, int]]:
    return [(x, y), (x + size, y), (x, y + size), (x + size, y + size)]


def is_in_bounds(
    mapping: dict[tuple[int, int], str], x: int, y: int, size: int
) -> bool:
    return all((x, y) in mapping for (x, y) in get_corners(x, y, size))


def is_square(mapping: dict[tuple[int, int], str], x: int, y: int, size: int) -> bool:
    entries = [mapping[x, y] for (x, y) in get_corners(x, y, size)]
    return all(e == "#" for e in entries)


def count_squares_from_pos(mapping: dict[tuple[int, int], str], x: int, y: int) -> int:
    if mapping[x, y] == ".":
        return 0

    count = 0
    size = 1

    while is_in_bounds(mapping, x, y, size):
        if is_square(mapping, x, y, size):
            count += 1
        size += 1

    return count


def count_all_squares(mapping: dict[tuple[int, int], str]) -> int:
    return reduce(
        lambda total, curr: total + count_squares_from_pos(mapping, curr[0], curr[1]),
        mapping.keys(),
        0,
    )


if __name__ == "__main__":
    for i, (sample, expected) in enumerate(samples.items()):
        mapping = create_map(sample)
        print(f"sample {i}: {count_all_squares(mapping)}, expected: {expected}")

    input = read_file("inputs/day03.txt")
    part_1 = count_all_squares(create_map(input))
    print(f"part 1: {part_1}")
