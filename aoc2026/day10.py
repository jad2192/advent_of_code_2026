import heapq

from aoc2026 import load_input, product

INF = 10_000_000_000
DIRS = [1j, 1, -1, -1j]


class RoboRythn:
    def __init__(self, maze_map_str: str):
        self.grid: set[complex] = set()
        self.robots: list[complex] = []
        self.safties: list[complex] = []
        for imag, row in enumerate(maze_map_str.splitlines()):
            for real, char in enumerate(row):
                z = complex(real, imag)
                if char != "#":
                    self.grid.add(z)
                if char == "S":
                    self.safties.append(z)
                if char == "@":
                    self.robots.append(z)
        self.robo_safety_dist: dict[complex, dict[complex, int]] = {robot: self._bfs(robot) for robot in self.robots}
        self.robot_safeties: dict[complex, complex] = {
            robot: s for robot, dists in self.robo_safety_dist.items() for s in self.safties if s in dists
        }
        self.dist_to_safe: dict[complex, dict[complex, int]] = {
            robot: self._bfs(self.robot_safeties[robot]) for robot in self.robots
        }

    def _bfs(self, robot: complex) -> dict[complex, int]:
        distances: dict[complex, int] = {robot: 0}
        search_space = [robot]
        for z in search_space:
            for w in [z + d for d in DIRS if z + d in self.grid]:
                if w not in distances:
                    distances[w] = distances[z] + 1
                    search_space.append(w)
        return distances

    def _ndim_move(self, vec: list[complex], delta: complex) -> list[complex] | None:
        if all(v + delta not in self.grid for v in vec):
            return None
        return [(v + delta) if (v + delta) in self.grid else v for v in vec]

    def _lower_bound(self, state: list[complex], robots: list[complex]) -> int:
        return max(self.dist_to_safe[robot][pos] for pos, robot in zip(state, robots))

    def _a_star(self) -> int:
        start = self.robots
        end = [self.robot_safeties[robot] for robot in start]
        queue: list[tuple[int, list[complex]]] = []
        g_score: dict[tuple[complex, ...], int] = {tuple(start): 0}
        tie_break = 0
        heapq.heappush(queue, (self._lower_bound(start, start), tie_break, start))
        while queue:
            v_f, _, v = heapq.heappop(queue)
            if v == end:
                return g_score[tuple(v)]
            if v_f > g_score.get(tuple(v), INF) + self._lower_bound(v, start):
                continue
            for w in [u for w in DIRS if (u := self._ndim_move(v, w))]:
                tie_break += 1
                if (g := g_score.get(tuple(v), INF) + 1) < g_score.get(tuple(w), INF):
                    g_score[tuple(w)] = g
                    heapq.heappush(queue, (g + self._lower_bound(w, start), tie_break, w))
        return INF

    def robo_safety_distance(self, multi_dim: bool = False) -> int:
        return (
            sum(self.robo_safety_dist[robot][self.robot_safeties[robot]] for robot in self.robots)
            if not multi_dim
            else self._a_star()
        )


# Solution:
test_mazes = [RoboRythn(maze) for maze in load_input(10, "test").split("\n\n")]
assert product([maze.robo_safety_distance() for maze in test_mazes]) == 48384
assert product([maze.robo_safety_distance(multi_dim=True) for maze in test_mazes]) == 21 * 16 * 34
mazes = [RoboRythn(maze) for maze in load_input(10, "main").split("\n\n")]
print(f"Part 1: {product([maze.robo_safety_distance() for maze in mazes])}")
print(f"Part 2: {product([maze.robo_safety_distance(multi_dim=True) for maze in mazes])}")
