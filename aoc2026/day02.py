from aoc2026 import load_input

RAINBOW = "roygbv"
RAINBOW_MAP = {color: k for k, color in enumerate(RAINBOW)}


def step_size(cur_c: str, next_c: str) -> int:
    delta = RAINBOW_MAP[next_c] - RAINBOW_MAP[cur_c]
    if delta <= 0:
        return 6 + delta
    return delta


def calc_distance(waypoints: str) -> int:
    distance = step_size("r", waypoints[0])
    for k in range(1, len(waypoints)):
        distance += step_size(waypoints[k - 1], waypoints[k])
    return distance


def _get_next_color(cur_c: str, choices: set[str]) -> str:
    for k in range(0, -5, -1):
        color = RAINBOW[(RAINBOW_MAP[cur_c] + k) % 6]
        if color in choices:
            return color
    return ""  # for linter, should never hit this


def calc_rearranged_distance(waypoints: str) -> int:
    color_counts: dict[str, int] = {}
    for c in waypoints:
        color_counts[c] = color_counts.get(c, 0) + 1
    color_set = set(color_counts)
    if len(color_set) == 1:
        return calc_distance(waypoints)
    color_order, cur_color = "", "r"
    while color_set:
        next_color = _get_next_color(cur_color, color_set)
        color_set.remove(next_color)
        color_order += next_color
        cur_color = next_color
    return calc_distance(color_order) + sum(6 * (color_counts[c] - 1) for c in color_order)


# Solution
# Tests
assert calc_distance("roygbv") == 11
assert calc_distance("vbgyor") == 30
assert calc_distance("vvvvvv") == 35

assert calc_rearranged_distance("rybryb") == 32
assert calc_rearranged_distance("vrvbvg") == 33
assert calc_rearranged_distance("groovyyoyo") == 55
assert calc_rearranged_distance("roygbvroygbvroygbv") == 103

waypoints = load_input(2, "main").strip()
print(f"Part 1: {calc_distance(waypoints)}")
print(f"Part 2: {calc_rearranged_distance(waypoints)}")
