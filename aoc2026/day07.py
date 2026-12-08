from aoc2026 import load_input

EPS = 1e-12


class Equation:
    def __init__(self, vars: list[str], coeffs: list[complex], val: complex):
        self.vars = vars
        self.coeffs = coeffs
        self.val = val


class MatrixEq:
    def __init__(self, row_vectors: list[list[complex]], val: list[complex]):
        if len(row_vectors) != len(val):
            raise ValueError("Matrix rows should match dimension of value vector")
        self.matrix = [list(row) for row in row_vectors]
        self.val = list(val)
        # M x N matrix (rows x columns)
        self.M = len(self.matrix)
        self.N = len(self.matrix[0])

    def _row_swap(self, i: int, j: int):
        self.matrix[i], self.matrix[j] = self.matrix[j], self.matrix[i]
        self.val[i], self.val[j] = self.val[j], self.val[i]

    def _scale_row(self, i: int, z: complex):
        self.matrix[i] = [w * z for w in self.matrix[i]]
        self.val[i] *= z

    def _find_pivot_col(self, i_start: int, j: int) -> int:
        i, imax, max_v = i_start, i_start, abs(self.matrix[i_start][j])
        while i <= self.M - 1:
            if abs(self.matrix[i][j]) > max_v:
                imax = i
                max_v = abs(self.matrix[i][j])
            i += 1
        return imax

    def _scale_and_add_rows(self, i: int, j: int, z: complex):
        self.matrix[i] = [w_i + z * w_j for w_i, w_j in zip(self.matrix[i], self.matrix[j])]
        self.val[i] += z * self.val[j]

    def solve(self):
        # Gauss Jordan via: https://en.wikipedia.org/wiki/Gaussian_elimination#Pseudocode
        pivot_row = 0
        for col in range(self.N):
            if pivot_row >= self.M:
                break
            i_max = self._find_pivot_col(pivot_row, col)
            if abs(self.matrix[i_max][col]) < EPS:
                # no pivot in this column, pass to next
                continue
            else:
                if i_max != pivot_row:
                    self._row_swap(pivot_row, i_max)
                pivot_scale = self.matrix[pivot_row][col]
                self._scale_row(pivot_row, 1 / pivot_scale)
                for r in range(self.M):
                    if r != pivot_row:
                        scale = self.matrix[r][col]
                        if abs(scale) > EPS:
                            self._scale_and_add_rows(r, pivot_row, -scale)
                pivot_row += 1


class ShovelMap:
    def __init__(self, instructions: list[str]):
        self.equations: list[Equation] = []
        self.loci_set: set[str] = set()
        for step in instructions:
            x, ref = tuple(step.split(" is "))
            self.loci_set.add(x)
            if ref.startswith("at"):
                r, i = ref[3:].split(",")
                self.equations.append(Equation([x], [1], complex(int(r), int(i))))
            elif "from" in ref:
                z, y = tuple(ref.split(" from "))
                zr, zi = z.split(",")
                # x - y = C
                self.loci_set.add(y)
                self.equations.append(Equation([x, y], [1, -1], complex(int(zr), int(zi))))
            else:
                y, z = tuple(ref[len("between ") :].split(" and "))
                self.loci_set.update({y, z})
                self.equations.append(Equation([x, y, z], [2, -1, -1], 0))
        self.loci = sorted(self.loci_set)  # order them now so we can reference for cooefficients:
        row_vectors: list[list[complex]] = [[0 + 0j] * len(self.loci) for _ in range(len(self.equations))]
        target_vector: list[complex] = [0 + 0j] * len(self.equations)
        for r, eq in enumerate(self.equations):  # type: ignore
            target_vector[r] = eq.val  # type: ignore
            for locus, coeff in zip(eq.vars, eq.coeffs):  # type: ignore
                row_vectors[r][self.loci.index(locus)] = coeff  # type: ignore
        self.matrix_eq = MatrixEq(row_vectors, target_vector)
        self.solved = False

    def get_coord(self, locus: str) -> complex:
        if not self.solved:
            self.matrix_eq.solve()
        solutions = {}
        for r in range(self.matrix_eq.M):
            # Find column in row r with non-zero coefficients
            pivot_col = next((c for c, coeff in enumerate(self.matrix_eq.matrix[r]) if abs(coeff) >= EPS), None)
            if pivot_col:
                solutions[pivot_col] = self.matrix_eq.val[r]

        return solutions[self.loci.index(locus)]


# Solution
test_instructions = ShovelMap(load_input(7, "test").splitlines())
assert test_instructions.get_coord("SHOVEL") == 10185 + 13797j
instructions = ShovelMap(load_input(7, "main").splitlines())
print(f"Part 1: {instructions.get_coord('SHOVEL')}")
print(f"Part 2: {instructions.get_coord('X')}")
