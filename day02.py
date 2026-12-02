from functools import reduce

samples1 = {"obbvb": 16, "roygbv": 11, "vbgyor": 30, "vvvvvv": 35}
samples2 = {"rybryb": 32, "vrvbvg": 33, "groovyyoyo": 55, "roygbvroygbvroygbv": 103}


def read_file(file_name: str) -> str:
    f = open(file_name, "r")
    contents = f.read().strip()
    f.close()
    return contents


def create_pairs(input: str, starting_pos: str = "r") -> list[tuple[str, str]]:
    return list(zip(starting_pos + input, input))


def calculate_positions(input: str) -> dict[str, int]:
    return {char: idx for idx, char in enumerate(input)}


def calculate_distance(current: str, next: str, positions: dict[str, int]) -> int:
    return (
        (positions[next] - positions[current]) % len(positions)
        if current != next
        else len(positions)
    )


def get_total_distance(input: str, positions: dict[str, int]) -> int:
    pairs = create_pairs(input)
    return reduce(
        (lambda total, pair: total + calculate_distance(pair[0], pair[1], positions)),
        pairs,
        0,
    )


def get_biggest_distance(
    curr: str, remaining: set[str], positions: dict[str, int]
) -> str:
    max_size = 0
    max_letter = ""
    for candidate in remaining:
        dist = calculate_distance(curr, candidate, positions)
        if dist > max_size:
            max_size = dist
            max_letter = candidate

    return max_letter


def rearrange_maximally(input: str, positions: dict[str, int]) -> str:
    output = []
    curr = "r"
    remaining = set(input)
    while remaining:
        output.extend([curr] * input.count(curr))
        remaining.remove(curr)
        curr = get_biggest_distance(curr, remaining, positions)

    return "".join(output)


if __name__ == "__main__":
    positions = calculate_positions("roygbv")

    for sample, expected in samples1.items():
        total = get_total_distance(sample, positions)
        print(f"For sample '{sample}' total distance is {total} (expected: {expected})")

    input = read_file("inputs/day02.txt")
    part_1 = get_total_distance(input, positions)
    print(f"Part 1: {part_1}")

    for sample, expected in samples2.items():
        total = get_total_distance(rearrange_maximally(sample, positions), positions)
        print(
            f"For sample '{sample}' maximal distance is {total} (expected: {expected})"
        )

    print(
        f"Part 2: {get_total_distance(rearrange_maximally(input, positions), positions)}"
    )
