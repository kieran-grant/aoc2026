from functools import reduce
from utils import read_file

sample1 = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

sample2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""


def chunk_string(input: str, length: int) -> list[str]:
    return [input[0 + i : length + i] for i in range(0, len(input), length)]


def compare(candidate: str, chunk: str) -> bool:
    return all(
        p[0] == p[1] or p[0] == "?" or p[1] == "?" for p in zip(candidate, chunk)
    )


def merge(candidate: str, chunk) -> str:
    new_candidate = []
    for l, r in zip(candidate, chunk):
        if l == "?":
            new_candidate.append(r)
        else:
            new_candidate.append(l)

    # pad out end of candidate if chunck is too short
    if len(candidate) > len(chunk):
        new_candidate.extend(list(candidate[len(chunk) :]))

    return "".join(new_candidate)


def count_minimal_instructions(input: str) -> int:
    candidate = input[0]
    remaining = input[1:]

    while True:
        # print(candidate, remaining)
        chunks = chunk_string(remaining, len(candidate))
        # print(chuncks)
        all_matches = True
        temp_candidate = candidate
        for chunk in chunks:
            # print(f"candidate: {temp_candidate}, chunck: {chunk}, ", end="")
            if compare(temp_candidate, chunk):
                temp_candidate = merge(temp_candidate, chunk)
                # print(f"fits: true, new_candidate: {temp_candidate}")
            else:
                # print(f"fits: false, moving onto next iteration...")
                all_matches = False
                break

        if all_matches:
            return len(candidate)

        candidate = candidate + remaining[0]
        tail = remaining[1:]
        remaining = tail

    return 0


def part_1(input: str) -> int:
    return reduce(
        lambda total, curr: total + count_minimal_instructions(curr),
        input.splitlines(),
        0,
    )


def part_2(input: str) -> int:
    return count_minimal_instructions("".join([l.strip() for l in input.splitlines()]))


if __name__ == "__main__":
    print(f"part 1 (sample): {part_1(sample1)}")
    print(f"part 1: {part_1(read_file('inputs/day04.txt'))}")
    print(f"part 2 (sample): {part_2(sample2)}")
    print(f"part 2: {part_2(read_file('inputs/day04.txt'))}")
