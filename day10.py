import numpy as np
from utils import read_file
from pprint import pprint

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


Subregion = dict[tuple[int, int], str]
# a region is a collection of subregions
Region = list[Subregion]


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


def part_1(input: str) -> int:
    parsed = parse(input)
    for i, region in enumerate(parsed):
        print(f"region {i}")
        for j, subregion in enumerate(region):
            print(f"subregion {j}")
            pprint(subregion)

    return 0


if __name__ == "__main__":
    input = read_file("inputs/day10.txt")
    part_1(sample)
    # part_1(input)
