from aoc2026 import load_input


def sort_ids_by_count(id_list: list[str]) -> list[str]:
    counter: dict[str, int] = {}
    for id_ in id_list:
        counter[id_] = 1 if id_ not in counter else counter[id_] + 1
    return sorted(list(counter), key=lambda v: -counter[v])


def id_mults(id_list: list[str]) -> tuple[int, int]:
    sorted_ids = sort_ids_by_count(id_list)
    most_comm = int(sorted_ids[0]) * int(sorted_ids[1]) * int(sorted_ids[2])
    least_comm = int(sorted_ids[-1]) * int(sorted_ids[-2]) * int(sorted_ids[-3])
    return most_comm, least_comm


# Solution
test_ids = load_input(1, "test").split("\n")
test = id_mults(test_ids)
assert test == (186276, 193050)
ids = load_input(1, "main").split("\n")
part1, part2 = id_mults(ids)
print(f"Part 1: {part1}")
print(f"Part 2: {part2}")
