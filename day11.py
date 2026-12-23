from utils import read_file
from typing import Callable, Any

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
        acc = eval(rhs)

    return acc


def part_1(instructions: str) -> int:
    return run_program(instructions, 2026)


def merge_ranges(ranges: list[list[int]]):
    if not ranges:
        return []

    sorted_ranges = sorted(ranges)
    merged = [sorted_ranges[0]]
    for current in sorted_ranges:
        previous = merged[-1]
        if current[0] <= previous[1] + 1:
            previous[1] = max(previous[1], current[1])
        else:
            merged.append(current)

    return merged


def get_inverse_instruction(instruction: str) -> str:
    if "acc + " in instruction:
        return instruction.replace("acc + ", "acc - ")

    if " - acc" in instruction:
        return instruction

    raise ValueError(f"{instruction} not invertable")


def split_instruction(instruction: str) -> tuple[str, str | None]:
    rhs = instruction.split("acc = ")[1]
    splits = rhs.split(" if ")
    if len(splits) == 2:
        return (splits[0], splits[1].lstrip("acc "))

    return (splits[0], None)


def prepare_instruction(
    instruction: str,
) -> tuple[
    Callable[[int], int],  # fn
    tuple[int | None, int | None] | None,  # active ranges
    tuple[int | None, int | None] | None,  # inactive ranges
]:
    fn_part, predicate_part = split_instruction(get_inverse_instruction(instruction))

    fn = eval(f"lambda acc: {fn_part}")

    if predicate_part is None:
        return fn, None, None

    operator, raw_n = predicate_part.split()
    n = int(raw_n)

    # active part is the part of the range where the function is applied
    # inactive part is the part of the range that is passed over
    active, inactive = {
        "<": ((None, n - 1), (n, None)),
        ">": ((n + 1, None), (None, n)),
    }[operator]

    return fn, active, inactive


def intersect_range(
    values: list[int], bounds: tuple[int | None, int | None]
) -> list[int] | None:
    low, high = values
    lower_bound, upper_bound = bounds

    if lower_bound is not None:
        low = max(low, lower_bound)

    if upper_bound is not None:
        high = min(high, upper_bound)

    return [low, high] if low <= high else None


def apply_instruction_to_range(instruction, values: list[int]) -> list[list[int]]:
    fn, active, inactive = instruction
    pre_image = sorted((fn(values[0]), fn(values[1])))

    if active is None:
        return [pre_image]

    return [
        r
        for r in (
            # don't want to take preimage values which would
            # end up outside of function application range
            intersect_range(pre_image, active),
            # take a copy of the original values which would have
            # been passed through from function
            intersect_range(values, inactive),
        )
        if r is not None
    ]


def get_valid_nums_from_ranges(ranges: list[list[int]]):
    total = 0
    for r in ranges:
        total += (r[1] - r[0]) + 1

    return total


def part_2(input: str):
    ranges = [[2026, 2026]]
    inverse_instructions = [
        prepare_instruction(i) for i in reversed(input.splitlines())
    ]

    for instruction in inverse_instructions:
        new_ranges = []
        for r in ranges:
            new_ranges.extend(apply_instruction_to_range(instruction, r))

        ranges = merge_ranges(new_ranges)

    return get_valid_nums_from_ranges(ranges)


if __name__ == "__main__":
    input = read_file("inputs/day11.txt")
    print("part 1 (sample):", part_1(sample))
    print("part 1:", part_1(input))
    print("part 2 (sample):", part_2(sample))
    print("part 2:", part_2(input))
