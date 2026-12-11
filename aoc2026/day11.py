from aoc2026 import load_input


def apply(acc: int, instruction: str) -> int:
    instruction = instruction[len("acc = ") :]
    op, int_ix = ("+", 1) if instruction.startswith("acc") else ("-", 0)
    if "if" in instruction:
        init_split = instruction.split("if acc ")
        ineq, bound = tuple(init_split[1].split())
        if ineq == ">" and acc <= int(bound):
            return acc
        if ineq == "<" and acc >= int(bound):
            return acc
        x = int(init_split[0].split(f" {op} ")[int_ix])
    else:
        x = int(instruction.split(f" {op} ")[int_ix])
    return acc + x if op == "+" else x - acc


INF_BOUND = float("inf")

# Endpoints may be -INF_BOUND / INF_BOUND for half-infinite intervals, e.g. (a, INF_BOUND)
type Interval = tuple[int | float, int | float] | tuple[()]


class InfInterval:
    def __init__(self, bound: int, is_upper: bool):
        # {x: x <= bound} if is_upper else {x: x >= bound}
        self.bound = bound
        self.is_upper = is_upper

    def intersection(self, interval: Interval) -> Interval:
        match (self.is_upper, self.bound):
            case True, b if b < interval[0]:
                return ()
            case True, b if interval[1] <= b:
                return interval
            case True, b:
                return (interval[0], b)
            case False, b if interval[1] < b:
                return ()
            case False, b if interval[0] >= b:
                return interval
            case False, b:
                return (b, interval[1])


type Segment = tuple[int | float, int | float, int]  # (lo, hi, count)


def normalize(segments: list[Segment]) -> list[Segment]:
    deltas: dict[int | float, int] = {}
    for lo, hi, c in segments:
        deltas[lo] = deltas.get(lo, 0) + c
        deltas[hi + 1] = deltas.get(hi + 1, 0) - c
    result: list[Segment] = []
    running, start = 0, None
    for z in sorted(deltas):
        if running and start is not None:
            result.append((start, z - 1, running))
        running += deltas[z]
        start = z
    return result


def segment_image(segments: list[Segment], instruction: str) -> list[Segment]:
    instruction = instruction[len("acc = ") :]
    op, int_ix = ("+", 1) if instruction.startswith("acc") else ("-", 0)
    moved: list[Segment] = []
    for lo, hi, c in segments:
        if "if" in instruction:
            init_split = instruction.split("if acc ")
            ineq, bound = tuple(init_split[1].split())
            a = int(init_split[0].split(f" {op} ")[int_ix])
            bound = int(bound)
            if ineq == "<":
                changed = InfInterval(bound - 1, is_upper=True).intersection((lo, hi))
                unchanged = InfInterval(bound, is_upper=False).intersection((lo, hi))
            else:
                changed = InfInterval(bound + 1, is_upper=False).intersection((lo, hi))
                unchanged = InfInterval(bound, is_upper=True).intersection((lo, hi))
            if unchanged:
                moved.append((*unchanged, c))
            if changed:
                moved.append((*apply_interval(changed, op, a), c))
        else:
            a = int(instruction.split(f" {op} ")[int_ix])
            moved.append((*apply_interval((lo, hi), op, a), c))
    return normalize(moved)


def count_preimages(target: int, instructions: list[str]) -> int:
    segments: list[Segment] = [(-INF_BOUND, INF_BOUND, 1)]
    for inst in instructions:
        segments = segment_image(segments, inst)
    return next((c for lo, hi, c in segments if lo <= target <= hi), 0)


def apply_interval(ivl: Interval, op: str, a: int) -> Interval:
    if not ivl:
        return ()
    return (ivl[0] + a, ivl[1] + a) if op == "+" else (a - ivl[1], a - ivl[0])


def reduce_apply(acc: int, instructions: list[str]) -> int:
    if len(instructions) == 1:
        return apply(acc, instructions[0])
    i0, *rem = instructions
    return reduce_apply(apply(acc, i0), rem)


# Solution
test_instructions = load_input(11, "test").splitlines()
assert reduce_apply(2026, test_instructions) == 3545
assert count_preimages(2026, test_instructions) == 40
instructions = load_input(11, "main").splitlines()
print(f"Part 1: {reduce_apply(2026, instructions) }")
print(f"Part 2: {count_preimages(2026, instructions)}")
