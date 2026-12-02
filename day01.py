from functools import reduce

sample: str = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse_lines(raw_input: str) -> list[int]:
    return [int(i) for i in raw_input.splitlines() if i.strip() != ""]


def read_file(file_location: str) -> str:
    file = open(file_location, "r")
    content = file.read()
    file.close()
    return content


def count_occurances(ints: list[int]) -> dict[int, int]:
    counts = {}
    for i in ints:
        if i in counts:
            counts[i] = counts[i] + 1
        else:
            counts[i] = 1

    return counts


def sort_dictionary_by_value(occurances: dict[int, int]) -> dict[int, int]:
    return dict(sorted(occurances.items(), key=lambda item: item[1], reverse=True))


def prod(xs: list[int]) -> int:
    return reduce(lambda result, current: result * current, xs, 1)


def part_1(input: str) -> int:
    lines = parse_lines(input)
    occurances = count_occurances(lines)
    sorted_occurances = sort_dictionary_by_value(occurances)
    top_3 = list(sorted_occurances.keys())[:3]
    part_1 = prod(top_3)
    return part_1


def part_2(input: str) -> int:
    lines = parse_lines(input)
    occurances = count_occurances(lines)
    sorted_occurances = sort_dictionary_by_value(occurances)
    bottom_3 = list(sorted_occurances.keys())[-3:]
    part_2 = prod(bottom_3)
    return part_2


if __name__ == "__main__":
    print(f"part 1 (sample): {part_1(sample)}")
    print(f"part 1: {part_1(read_file('inputs/day01.txt'))}")
    print(f"part 2 (sample): {part_2(sample)}")
    print(f"part 2: {part_2(read_file('inputs/day01.txt'))}")
