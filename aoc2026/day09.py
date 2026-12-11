from aoc2026 import load_input

TILE_DIRS: dict[str, tuple[set[complex], int]] = {
    "|": ({1j, -1j}, 2),
    "-": ({1, -1}, 3),
    "F": ({1, 1j}, 5),
    "7": ({-1, 1j}, 7),
    "L": ({1, -1j}, 11),
    "J": ({-1, -1j}, 13),
}

DIRS = {1, -1, 1j, -1j}


class ConnectedComponent:
    def __init__(self, tile_grid: dict[complex, str], board_state: "BoardGrid"):
        self.tile_grid = tile_grid
        self.tile_set = set(tile_grid)
        self.open_ends: dict[complex, set[complex]] = {}
        self._update_open_ends(board_state)

    def _update_open_ends(self, board_state: "BoardGrid"):
        self.open_ends = {
            # track influx directions
            z: {-w for w in TILE_DIRS[t][0] if z + w in board_state.damages}
            for z, t in self.tile_grid.items()
            if {w for w in TILE_DIRS[t][0] if z + w in board_state.damages}
        }

    def refresh_open_ends(self, cells: set[complex], board_state: "BoardGrid", log: list | None = None):
        """Recompute the open ends of just these cells (those in this component), e.g. around a new tile.

        log, if given, gets (component, cell, old open ends or None) for each cell, so the change can be undone."""
        for z in cells & self.tile_set:
            if log is not None:
                log.append((self, z, self.open_ends.get(z)))
            influx = {-w for w in TILE_DIRS[self.tile_grid[z]][0] if z + w in board_state.damages}
            if influx:
                self.open_ends[z] = influx
            else:
                self.open_ends.pop(z, None)

    def add_tile(self, z: complex, board_state: "BoardGrid", log: list | None = None):
        self.tile_grid |= {z: board_state.grid[z]}
        self.tile_set.add(z)
        # Only z and its neighbors' open ends can change
        self.refresh_open_ends({z} | {z + w for w in DIRS}, board_state, log)

    def remove_tile(self, z: complex):
        """Undo add_tile's tile (its open end changes are undone from the log)."""
        del self.tile_grid[z]
        self.tile_set.discard(z)

    def connects_to(self, z: complex, board_state: "BoardGrid") -> bool:
        d1, d2 = tuple(TILE_DIRS[board_state.grid[z]][0])
        d1c = d1 in self.open_ends.get(z + d1, set())
        d2c = d2 in self.open_ends.get(z + d2, set())
        # Can't connect two open ends to form a cycle unless the last tile placed
        return (d1c | d2c) and not (d1c and d2c and (len(board_state.grid) > len(board_state.tiles)))


class DisjointComponentSet:
    def __init__(self, components: list[ConnectedComponent]):
        self.components = sorted(components, key=lambda c: -len(c.tile_set))
        # Tile -> its component, so a tile's component is a lookup rather than a scan
        self.owner: dict[complex, ConnectedComponent] = {z: c for c in self.components for z in c.tile_set}
        # One entry per add_tile: (z, what it did, open end changes), so undo_last can reverse it
        self._history: list[tuple[complex, tuple, list]] = []

    def _merge(self, z: complex, merge_comps: list[ConnectedComponent], board_state: "BoardGrid"):
        """Replace the components z joins with one new component; the old ones are left untouched (for undo)."""
        tile_grid = {z: board_state.grid[z]}
        for c in merge_comps:
            tile_grid |= c.tile_grid
        base = ConnectedComponent(tile_grid, board_state)
        old = [c for c in self.components if c not in merge_comps]
        self.components = sorted([base] + old, key=lambda c: -len(c.tile_set))
        self.owner |= dict.fromkeys(base.tile_set, base)

    def add_tile(self, z: complex, board_state: "BoardGrid"):
        # Only the components of z's neighbors can connect to z (their open ends still point into it)
        nbr_comps = {self.owner[z + w] for w in DIRS if z + w in self.owner}
        cxns = [c for c in nbr_comps if c.connects_to(z, board_state)]
        log: list = []
        match len(cxns):
            case 0:
                comp = ConnectedComponent({z: board_state.grid[z]}, board_state)
                self.components.append(comp)
                self.owner[z] = comp
                record: tuple = ("new", comp)
            case 1:
                cxns[0].add_tile(z, board_state, log)
                self.owner[z] = cxns[0]
                record = ("extend", cxns[0])
            case _:  # Can be at most 2
                old_components = self.components
                self._merge(z, cxns, board_state)
                record = ("merge", old_components, cxns)
        # Neighbors that pointed into z without connecting (e.g. other components) lose that open end too
        for c in nbr_comps - set(cxns):
            c.refresh_open_ends({z + w for w in DIRS}, board_state, log)
        self._history.append((z, record, log))

    def undo_last(self) -> complex:
        """Reverse the last add_tile; returns its tile."""
        z, record, log = self._history.pop()
        for c, cell, old in reversed(log):
            if old is None:
                c.open_ends.pop(cell, None)
            else:
                c.open_ends[cell] = old
        match record:
            case ("new", comp):
                self.components.remove(comp)
                del self.owner[z]
            case ("extend", comp):
                comp.remove_tile(z)
                del self.owner[z]
            case ("merge", old_components, merged):
                self.components = old_components
                for c in merged:
                    self.owner |= dict.fromkeys(c.tile_set, c)
                del self.owner[z]
        return z


class BoardGrid:
    def __init__(self, grid_init: str):
        self.grid: dict[complex, str] = {}
        self.damages: set[complex] = set()
        self.tiles: set[complex] = set()
        grid_split = grid_init.splitlines()
        for imag, row in enumerate(grid_split):
            for real, char in enumerate(row):
                z = complex(real, imag)
                if char == "#":
                    # Don't track obstructions on grid
                    pass
                elif char == ".":
                    self.damages.add(z)
                    self.grid[z] = char
                else:
                    self.tiles.add(z)
                    self.grid[z] = char
        self._fill_resolvable()
        self.components: DisjointComponentSet = self._build_components()

    def _build_components(self) -> DisjointComponentSet:
        """The connected components of the placed tiles, flood filled along pipes that point at each other."""
        comps: list[ConnectedComponent] = []
        overall_seen: set[complex] = set()
        for root in self.tiles:
            if root in overall_seen:
                continue
            comp_stack, comp_tiles = [root], {root}
            while comp_stack:
                z = comp_stack.pop()
                nbrs = {
                    z + w
                    for w in TILE_DIRS[self.grid[z]][0]
                    if z + w in self.tiles and -w in TILE_DIRS[self.grid[z + w]][0] and z + w not in comp_tiles
                }
                comp_stack.extend(nbrs)
                comp_tiles.update(nbrs)
            comps.append(ConnectedComponent({z: self.grid[z] for z in comp_tiles}, self))
            overall_seen.update(comp_tiles)
        return DisjointComponentSet(comps)

    def _impossible_dirs(self, z: complex) -> set[complex]:
        return {
            w
            for w in DIRS
            if z + w not in self.grid or z + w in self.tiles and -w not in TILE_DIRS[self.grid[z + w]][0]
        }

    def _outfluxes(self, z: complex) -> set[complex]:
        return set(w for w in DIRS if z + w in self.tiles and -w in TILE_DIRS[self.grid[z + w]][0])

    def _fill_resolvable(self):
        delta = len(self.damages)
        while delta > 0:
            start_len = int(len(self.damages))
            remove = set()
            # Only 2 possible directoins -> we immediatly know
            for z in self.damages:
                impos_dirs = self._impossible_dirs(z)
                if len(impos_dirs) == 2:
                    pos_dirs = DIRS.difference(impos_dirs)
                    remove.add(z)
                    self.grid[z] = next(tile for tile, tdir in TILE_DIRS.items() if tdir[0] == pos_dirs)
            # Now influxes / 2 necessary influx means we know
            self.damages.difference_update(remove)
            self.tiles.update(remove)
            for z in self.damages:
                outfluxes = self._outfluxes(z)
                if len(outfluxes) == 2:
                    remove.add(z)
                    self.grid[z] = next(tile for tile, tdir in TILE_DIRS.items() if tdir[0] == outfluxes)
            self.damages.difference_update(remove)
            self.tiles.update(remove)
            delta = start_len - len(self.damages)

    def _get_nec_dirs(self) -> dict[complex, set[complex]]:
        result: dict[complex, set[complex]] = {}
        for c in self.components.components:
            for z, influx in c.open_ends.items():
                for v in influx:
                    result.setdefault(z - v, set()).add(v)
        return result

    # --- Candidates ---

    def _component_of(self, z: complex) -> "ConnectedComponent | None":
        """The component containing tile z, or None if z isn't a placed tile."""
        return self.components.owner.get(z)

    def get_candidate_tiles(self, z: complex, nec_dirs: dict[complex, set[complex]] | None = None) -> list[str]:
        """Tiles that fit empty cell z: every necessary direction, no impossible one, and no early loop (both ends
        plugging open ends of the same component) unless z is the last empty cell.

        nec_dirs is _get_nec_dirs()'s result when checking many cells; without it, z's necessary directions are its
        outfluxes (the same set, found from its 4 neighbors)."""
        nec = nec_dirs.get(z, set()) if nec_dirs is not None else self._outfluxes(z)
        impossible = self._impossible_dirs(z)
        if len(nec) > 2 or len(impossible) > 2:
            return []
        possible = DIRS - impossible
        if len(nec) == 2 and self.damages != {z}:
            c1, c2 = (self._component_of(z + w) for w in nec)
            if c1 is not None and c1 is c2:
                return []
        return [tile for tile, (dirs, _) in TILE_DIRS.items() if nec <= dirs <= possible]

    def get_frontier_candidates(self) -> dict[complex, list[str]]:
        """Candidate tiles for every empty cell an open end points into, so each placement extends a component."""
        nec_dirs = self._get_nec_dirs()
        return {z: self.get_candidate_tiles(z, nec_dirs) for z in nec_dirs}

    # --- Search ---

    def _place(self, z: complex, tile: str) -> None:
        self.grid[z] = tile
        self.damages.remove(z)
        self.tiles.add(z)
        self.components.add_tile(z, self)

    def _undo(self, placed: list[complex]) -> None:
        """Empty the given cells again, last placed first, reversing each placement's component changes."""
        for z in reversed(placed):
            undone = self.components.undo_last()
            if undone != z:
                raise RuntimeError(f"Undo out of order: expected {z}, undid {undone}")
            self.grid[z] = "."
            self.tiles.remove(z)
            self.damages.add(z)

    def _place_forced(self) -> list[complex] | None:
        """Place one-candidate frontier cells, one at a time, until none are left.

        Returns the cells placed, or None (with those placements undone) if some frontier cell has no candidate.
        One at a time because each placement can change, or rule out, the others.
        """
        placed: list[complex] = []
        frontier = self.get_frontier_candidates()
        while True:
            if any(not tiles for tiles in frontier.values()):
                self._undo(placed)
                return None
            z = next((u for u, tiles in frontier.items() if len(tiles) == 1), None)
            if z is None:
                return placed
            n_comps = len(self.components.components)
            self._place(z, frontier.pop(z)[0])
            placed.append(z)
            if len(self.components.components) < n_comps or len(self.damages) == 1:
                # A merge can turn any frontier cell into an early loop, and the last cell may now close the loop
                frontier = self.get_frontier_candidates()
                continue
            # Otherwise only z's empty neighbors changed: they may join, or leave, the frontier
            for u in (z + w for w in DIRS if z + w in self.damages):
                if self._outfluxes(u):
                    frontier[u] = self.get_candidate_tiles(u)
                else:
                    frontier.pop(u, None)

    def _largest_neighbor_component(self, z: complex) -> int:
        """The size of the largest component next to z (0 if none)."""
        return max((len(c.tile_set) for w in DIRS if (c := self._component_of(z + w)) is not None), default=0)

    def _is_resolved(self) -> bool:
        comps = self.components.components
        return not self.damages and len(comps) == 1 and not comps[0].open_ends

    def _regions_ok(self) -> bool:
        """Whether the empty cells can still be filled into one loop.

        An empty region (empty cells joined up / down / left / right) is filled by path pieces that each enter and
        leave through open ends pointing into it, so it needs an even, nonzero number of them. And paths only join
        through shared regions, so the paths and regions together must be connected.
        """
        if not self.damages:
            return True
        comps = self.components.components
        if any(not c.open_ends for c in comps):
            return False  # a closed loop with cells still empty
        nec = self._get_nec_dirs()
        owner = self.components.owner
        region_comps: list[set[int]] = []
        comp_regions: dict[int, list[int]] = {}
        seen: set[complex] = set()
        for start in self.damages:
            if start in seen:
                continue
            seen.add(start)
            stack, n_ends, touching = [start], 0, set()
            while stack:
                z = stack.pop()
                for v in nec.get(z, ()):  # v points from empty cell z back at the tile whose open end this is
                    n_ends += 1
                    touching.add(id(owner[z + v]))
                for w in DIRS:
                    if z + w in self.damages and z + w not in seen:
                        seen.add(z + w)
                        stack.append(z + w)
            if n_ends == 0 or n_ends % 2:
                return False
            for c in touching:
                comp_regions.setdefault(c, []).append(len(region_comps))
            region_comps.append(touching)
        # Every path and region must be reachable from the first region
        seen_regions, seen_comps, stack_r = {0}, set(), [0]
        while stack_r:
            r = stack_r.pop()
            for c in region_comps[r] - seen_comps:
                seen_comps.add(c)
                for r2 in comp_regions[c]:
                    if r2 not in seen_regions:
                        seen_regions.add(r2)
                        stack_r.append(r2)
        return len(seen_regions) == len(region_comps) and len(seen_comps) == len(comps)

    def _fully_resolve(self) -> bool:
        """Fill the damaged cells so the pipes form one closed loop; True if solved, else the board is unchanged."""
        placed = self._place_forced()
        if placed is None:
            return False
        if not self._regions_ok():
            self._undo(placed)
            return False
        if not self.damages:
            if self._is_resolved():
                return True
            self._undo(placed)
            return False
        frontier = self.get_frontier_candidates()
        if not frontier:  # empty cells left, but no open end can reach them
            self._undo(placed)
            return False
        # Most constrained cell first; ties go to the cell extending the largest component, to hit dead ends sooner
        z, tiles = min(frontier.items(), key=lambda zt: (len(zt[1]), -self._largest_neighbor_component(zt[0])))
        for tile in tiles:
            self._place(z, tile)
            if self._fully_resolve():
                return True
            self._undo([z])
        self._undo(placed)
        return False

    def print_time(self, fully_resolved: bool = False) -> int:
        if fully_resolved:
            self._fully_resolve()
        return int(sum(TILE_DIRS[self.grid[z]][1] * (1 + z.imag + 1000 * z.real) for z in self.tiles))


# Solution
test_board = BoardGrid(load_input(9, "test"))
test_board2 = BoardGrid(load_input(9, "test2"))
test_board3 = BoardGrid(load_input(9, "test3"))
assert test_board.print_time() == 290521
assert test_board.print_time(fully_resolved=True) == 662985
assert test_board2.print_time() == 50104
assert test_board3.print_time() == 1853455
assert test_board3.print_time(fully_resolved=True) == 2663193

board = BoardGrid(load_input(9, "main"))
print(f"Part 1: {board.print_time()}")
print(f"Part 2: {board.print_time(fully_resolved=True)}")
