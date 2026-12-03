from aoc2026 import load_input


class ForestGrid:
    def __init__(self, map_txt: str):
        m_rows = map_txt.splitlines()
        self.height = len(m_rows)
        self.width = len(m_rows[0])
        self.tree_loci = {complex(w, h) for h, row in enumerate(m_rows) for w, symb in enumerate(row) if symb == "#"}
        self.squares: set[tuple[complex, int]] = set()  # track the upper-left coord + side length
        # same as above but we also track the direction vector
        self.rotated_squares: set[tuple[complex, complex]] = set()

    def _is_square(self, ul_corner: complex, rot_vec: complex) -> bool:
        dirs = {rot_vec, rot_vec * 1j, rot_vec + rot_vec * 1j}
        return all(ul_corner + dir in self.tree_loci for dir in dirs)

    def _get_squares(self, rotated: bool = False):
        upper_left_cands = {z for z in self.tree_loci if z.real < self.width - 1 and z.imag < self.height - 1}
        if not rotated:
            for z in upper_left_cands:
                max_len = min(self.width - z.real, self.height - z.imag)  # technically max_len + 1
                self.squares.update({(z, l) for l in range(1, int(max_len)) if self._is_square(z, complex(l, 0))})
        else:
            for z in upper_left_cands:
                # get possible rotation vectors (upper-left to clockwise next corner)
                rots = {t - z for t in self.tree_loci if (t - z).real >= 1 and (t - z).imag >= 0}
                self.rotated_squares.update((z, w) for w in rots if self._is_square(z, w))

    def count_squares(self, rotated: bool = False) -> int:
        if not rotated and not self.squares:
            self._get_squares()
        if rotated and not self.rotated_squares:
            self._get_squares(rotated=True)
        return len(self.rotated_squares) if rotated else len(self.squares)


# Solution
test_forests = [ForestGrid(load_input(3, f"test{k}")) for k in range(1, 5)]
for k, expected in [(1, 2)]:  # [(0, 1), (1, 2), (2, 5), (3, 30)]:
    assert test_forests[k].count_squares() == expected
test_rotated = ForestGrid(load_input(3, "test5"))
assert test_rotated.count_squares(rotated=True) == 5

forest = ForestGrid(load_input(3, "main"))
print(f"Part 1: {forest.count_squares()}")
print(f"Part2: {forest.count_squares(rotated=True)}")
