samples = {
    "rgbrgbrgbr": 3,
    "?rv": 2,
    "o??v???y": 5,
    "??bg?v??": 4,
    "??b?????": 1,
    "???": 1,
}


def chunk_string(input: str, length: int) -> list[str]:
    return [input[0 + i : length + i] for i in range(0, len(input), length)]


def calculate_matches(candidate: str, chunk: str) -> tuple[bool, str]:
    pairs = zip(candidate, chunk)  # pairwise letter comparison
    temp_candidate = []
    for l, r in pairs:
        # print(f"comparing l: {l}, r: {r}")
        # if left is a wildcard, swap it with the right
        # (whether it's a wildcard or not) and continue
        if l == "?":
            temp_candidate.append(r)
        # if left is not a wildcard, and right is a wildcard
        # or left and right are concrete and match,
        # we take the left and continue
        elif r == "?" or l == r:
            temp_candidate.append(l)
        # if neither left or right are wildcards and don't match
        # then return early, with negative result
        else:
            return (False, candidate)

    if len(candidate) > len(temp_candidate):
        return (True, candidate)

    return (True, "".join(temp_candidate))


def count_minimal_instructions(input: str) -> int:
    candidate = input[0]
    remaining = input[1:]

    while True:
        # print(candidate, remaining)
        chuncks = chunk_string(remaining, len(candidate))
        # print(chuncks)
        all_matches = True
        for chunck in chuncks:
            matches, new_candidate = calculate_matches(candidate, chunck)
            if matches:
                candidate = new_candidate
            else:
                all_matches = False
                break

        if all_matches:
            return len(candidate)

        candidate = candidate + remaining[0]
        tail = remaining[1:]
        remaining = tail

    return 0


if __name__ == "__main__":
    for sample, expected in samples.items():
        print(
            f"sample: {sample}, result: {count_minimal_instructions(sample)}, expected: {expected}"
        )
