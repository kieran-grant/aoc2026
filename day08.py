from dataclasses import dataclass
from utils import read_file
from math import sqrt, ceil

sample = """Seed: abcde
Password start: 60
Password length: 8"""

PART_2_FACTOR = 100_000_000_000_000


@dataclass
class Data:
    seed: str
    start: int
    length: int


def parse(input: str) -> Data:
    lines = input.splitlines()
    seed = lines[0].removeprefix("Seed: ")
    start = int(lines[1].removeprefix("Password start: "))
    length = int(lines[2].removeprefix("Password length: "))

    return Data(seed, start, length)


def get_steps(target_end: int):
    c_coeff = -2 * (target_end)
    positive_root = -0.5 + 0.5 * sqrt(1 - 4 * c_coeff)
    return ceil(positive_root)


def get_len_string(seed: str, N: int):
    return int(len(seed) + ((N * (N + 1)) * 0.5))


def get_letter_at_idx(target_idx: int, seed: str) -> str:
    seed_len = len(seed)
    while target_idx > seed_len:
        # how many algorithm steps do we need to reach that idx
        required_steps = get_steps(target_idx - seed_len)

        # what is the full string length after the above number of steps
        string_len_at_steps = get_len_string(seed, required_steps)

        # since the target is a copy of a letter at the start of the word
        # we can just find the index of that
        target_idx = required_steps + string_len_at_steps - target_idx

    # once we are at the length of the seed, we can just find the original letter
    # need to adjust for the off by 1 error given by the target_idx
    return seed[target_idx - 1]


def optimised_algo(data: Data) -> str:
    return "".join(
        get_letter_at_idx(i, data.seed)
        for i in range(data.start, data.start + data.length)
    )


def naive_algo(data: Data) -> str:
    password_string = data.seed
    N = 1

    while len(password_string) <= (data.start + data.length):
        substring = password_string[N - 1 : 2 * N - 1]
        # print(f"[Step {str(N).ljust(3)}] substring: {substring}")
        new_password_string = password_string + substring[::-1]

        password_string = new_password_string
        N = N + 1

    return password_string[data.start - 1 : (data.start - 1 + data.length)]


def part_1(input: str) -> str:
    parsed = parse(input)

    return naive_algo(parsed)


def part_2(input: str) -> str:
    parsed = parse(input)
    parsed.start += PART_2_FACTOR

    return optimised_algo(parsed)


if __name__ == "__main__":
    input = read_file("inputs/day08.txt")
    print("part 1 (sample):", part_1(sample))
    print("part 1:", part_1(input))

    print("part 2 (sample):", part_2(sample))
    print("part 2:", part_2(input))
