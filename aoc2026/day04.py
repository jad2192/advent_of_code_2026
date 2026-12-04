from aoc2026 import load_input


def check_min(seq_len: int, color_positions: list[tuple[int, str]]) -> bool:
    seq_hash: dict[int, str] = {}
    for pos, color in color_positions:
        if seq_hash.get(pos % seq_len, color) != color:
            return False
        seq_hash[pos % seq_len] = color
    return True


def get_min_instructions(barcode: str) -> int:
    colors, positiions = set(), []
    for k, c in enumerate(barcode):
        if c == "?":
            continue
        colors.add(c)
        positiions.append((k, c))
    if len(colors) <= 1:
        return 1
    for l in range(len(colors), len(barcode)):
        if check_min(l, positiions):
            return l
    return len(barcode)


# Solution
test_codes = load_input(4, "test").splitlines()
assert sum(get_min_instructions(bc) for bc in test_codes) == 16
barcodes = load_input(4, "main").splitlines()
print(f"Part 1: {sum(get_min_instructions(bc) for bc in barcodes)}")
print(f"Part 2: {get_min_instructions(''.join(barcodes))}")
