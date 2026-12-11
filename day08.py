from dataclasses import dataclass
from utils import read_file

sample = """Seed: abcde
Password start: 60
Password length: 8"""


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


def naive_algo(data: Data) -> str:
    password_string = data.seed
    N = 1

    while len(password_string) <= (data.start + data.length):
        substring = password_string[N - 1 : 2 * N - 1]
        new_password_string = password_string + substring[::-1]

        # print(
        #     f"[Step {N}] input: {password_string}, substring: {substring}, output: {new_password_string}"
        # )

        password_string = new_password_string
        N = N + 1

    return password_string[data.start - 1 : (data.start - 1 + data.length)]


if __name__ == "__main__":
    input = read_file("inputs/day08.txt")
    print("part 1 (sample):", naive_algo(parse(sample)))
    print("part 1:", naive_algo(parse(input)))
