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
    # check pairwise characters, either for equality, or if one of them is a wildcard
    return all(l == r or l == "?" or r == "?" for l, r in zip(candidate, chunk))


def merge(candidate: str, chunk) -> str:
    # create new candidate by filling in requirements found in the target chunks
    new_candidate = [r if l == "?" else l for l, r in zip(candidate, chunk)]

    # need to pad out the remainder of the candidate if the chunk is smaller than candidate
    return "".join(new_candidate) + candidate[len(chunk) :]


def check_chunks(candidate: str, chunks: list[str]):
    # base case: we have gone through all chuncks matching at each step
    if not chunks:
        return True

    chunk, *remaining = chunks
    if not compare(candidate, chunk):
        return False

    return check_chunks(merge(candidate, chunk), remaining)


def head_and_tail(input: str) -> tuple[str, str]:
    return (input[0], input[1:])


def count_minimal_instructions(input: str) -> int:
    candidate = input[0]
    remaining = input[1:]

    # would have prefered to use recursion, but hit python's recursion limit
    while True:
        chunks = chunk_string(remaining, len(candidate))
        if check_chunks(candidate, chunks):
            return len(candidate)

        head, tail = head_and_tail(remaining)
        candidate = candidate + head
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
