from functools import reduce
from itertools import accumulate
from utils import read_file

samples_1 = {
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

samples_2 = {
    """#######
#######
#######
#######
#######
#######
#######
""": 196,
}


def create_map(input: str) -> dict[tuple[int, int], str]:
    return {
        (row, col): char
        for row, line in enumerate(input.splitlines())
        for col, char in enumerate(line)
    }


def rotate_vector(vec: tuple[int, int]):
    # rotating a vector (a,b) is the same as (b,-a)
    return (vec[1], vec[0] * -1)


def create_quadrangle(
    x: int, y: int, x_delta: int, y_delta: int
) -> list[tuple[int, int]]:
    """
    Creates the vertices of a quadrangal given:
    x => initial x position
    y => initial y potition
    x_delta => how many squares to move down for second vertex
    y_delta => how many squares to move across for second vertex
    """

    output = [(x, y)]
    vec = (x_delta, y_delta)
    for _ in range(3):
        x += x_delta
        y += y_delta
        output.append((x, y))
        (x_delta, y_delta) = rotate_vector((x_delta, y_delta))

    return output


def get_corners(x: int, y: int, size: int) -> list[tuple[int, int]]:
    return create_quadrangle(x, y, x_delta=0, y_delta=size)


def is_in_bounds(
    mapping: dict[tuple[int, int], str], corners: list[tuple[int, int]]
) -> bool:
    return all(corner in mapping for corner in corners)


def all_trees(
    mapping: dict[tuple[int, int], str], corners: list[tuple[int, int]]
) -> bool:
    return all(mapping[corner] == "#" for corner in corners)


def count_squares_from_pos(mapping: dict[tuple[int, int], str], x: int, y: int) -> int:
    if mapping[x, y] == ".":
        return 0

    count = 0
    size = 1

    corners = get_corners(x, y, size)
    while is_in_bounds(mapping, corners):
        if all_trees(mapping, corners):
            count += 1
        size += 1
        corners = get_corners(x, y, size)

    return count


def count_squares_from_pos_with_rotations(
    mapping: dict[tuple[int, int], str], x: int, y: int, limit: int
) -> int:
    if mapping[x, y] == ".":
        return 0

    count = 0
    for x_delta in range(limit - x):
        for y_delta in range(1, limit - y):
            corners = create_quadrangle(x, y, x_delta, y_delta)
            if is_in_bounds(mapping, corners) and all_trees(mapping, corners):
                count += 1

    return count


def count_all_squares(mapping: dict[tuple[int, int], str]) -> int:
    return reduce(
        lambda total, curr: total + count_squares_from_pos(mapping, curr[0], curr[1]),
        mapping.keys(),
        0,
    )


def count_all_squares_with_rotations(
    mapping: dict[tuple[int, int], str], limit: int
) -> int:
    return reduce(
        lambda total, curr: (
            total
            + count_squares_from_pos_with_rotations(mapping, curr[0], curr[1], limit)
        ),
        mapping.keys(),
        0,
    )


if __name__ == "__main__":
    input = read_file("inputs/day03.txt")
    for i, (sample, expected) in enumerate(samples_1.items()):
        mapping = create_map(sample)
        print(f"sample {i}: {count_all_squares(mapping)}, expected: {expected}")

    part_1 = count_all_squares(create_map(input))
    print(f"part 1: {part_1}")

    for i, (sample, expected) in enumerate(samples_2.items()):
        mapping = create_map(sample)
        limit = len(sample.splitlines()[0])
        print(
            f"sample {i}: {count_all_squares_with_rotations(mapping, limit)}, expected: {expected}"
        )

    part_2 = count_all_squares_with_rotations(
        create_map(input), len(input.splitlines()[0])
    )
    print(f"part 2: {part_2}")
