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


def merge_ranges(ranges: list[list[int]]):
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


def part_1(instructions: str) -> int:
    return run_program(instructions, 2026)


def apply_fn_part(fn_part: str, acc: int) -> int:
    rhs = fn_part.replace("acc", str(acc))
    acc = eval(rhs)
    return acc


def split_instruction(instruction: str) -> tuple[str, str | None]:
    rhs = instruction.split("acc = ")[1]
    splits = rhs.split(" if ")
    if len(splits) == 2:
        return (splits[0], splits[1].lstrip("acc "))

    return (splits[0], None)


def negate_predicate(operator: str) -> str:
    if operator == "<":
        return ">="

    if operator == ">":
        return "<="

    return operator


def apply_predicate_to_range(
    operator: str, n: int, values: list[int]
) -> list[int] | None:
    new_vals = None
    match operator:
        case "<":
            new_vals = [values[0], min(values[1], n - 1)]
        case "<=":
            new_vals = [values[0], min(values[1], n)]
        case ">":
            new_vals = [max(values[0], n + 1), values[1]]
        case ">=":
            new_vals = [max(values[0], n), values[1]]

    return None if new_vals is not None and new_vals[0] > new_vals[1] else new_vals


def apply_instruction_to_range(instruction: str, values: list[int]) -> list[list[int]]:
    output = []

    fn_part, predicate_part = split_instruction(instruction)
    # always get the preimage of the current range
    pre_image = sorted(
        [apply_fn_part(fn_part, values[0]), apply_fn_part(fn_part, values[1])]
    )

    if predicate_part is None:
        return [pre_image]

    n = int(predicate_part.split()[1])
    operator = predicate_part.split()[0]
    # I don't think we can take the pre-image indiscriminately, we need to only keep those that meet the predicate
    applied_pre_image = apply_predicate_to_range(operator, n, pre_image)
    # Also need to get the values in the image which would have passed over the predicate
    pass_through = apply_predicate_to_range(negate_predicate(operator), n, values)

    output = []
    if applied_pre_image is not None:
        output.append(applied_pre_image)

    if pass_through is not None:
        output.append(pass_through)

    return output


def get_valid_nums_from_ranges(ranges: list[list[int]]):
    total = 0
    for r in ranges:
        total += (r[1] - r[0]) + 1

    return total


def part_2(input: str):
    ranges = [[2026, 2026]]
    inverse_instructions = [
        get_inverse_instruction(i) for i in reversed(input.splitlines())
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
