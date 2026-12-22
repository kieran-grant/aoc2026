from utils import read_file

sample = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


def run_program(instructions: str, item_number: int) -> int:
    acc = item_number
    for instruction in instructions.splitlines():
        rhs = instruction.split("acc = ")[1]
        rhs = rhs + " else acc" if " if " in rhs else rhs
        rhs = rhs.replace("acc", str(acc))
        # print(f"evaluating {rhs}...")
        acc = eval(rhs)
        # print(f"new acc: {acc}")

    return acc


def part_1(instructions: str) -> int:
    return run_program(instructions, 2026)


if __name__ == "__main__":
    input = read_file("inputs/day11.txt")
    print("part 1 (sample):", part_1(sample))
    print("part 1:", part_1(input))
