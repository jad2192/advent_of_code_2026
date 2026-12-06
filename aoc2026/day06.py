from aoc2026 import load_input


class LightArray:
    def __init__(self, edge_diagram: str):
        self.edges: dict[str, set[str]] = {}
        self.coords: dict[str, complex] = {}
        self.edge_rays: list[list[str]] = []
        for line in edge_diagram.splitlines():
            root, edges = tuple(line.split("-"))
            root_e = self.edges.get(root, set())
            for edge in edges.split(","):
                edge_e = self.edges.get(edge, set()) | {root}
                self.edges[edge] = edge_e
                root_e.add(edge)
            self.edges[root] = root_e

    def find_outer_edge(self) -> list[list[str]]:
        if self.edge_rays:
            return self.edge_rays
        outer_edge = {id_ for id_ in self.edges if len(self.edges[id_]) <= 3}
        corners = [id_ for id_ in outer_edge if len(self.edges[id_]) == 2]
        edge_rays: list[list[str]] = []
        cur_id = corners.pop()
        cur_ray = [cur_id]
        outer_edge.remove(cur_id)
        while outer_edge:
            cur_id = next(id_ for id_ in self.edges[cur_id] if id_ in outer_edge)
            cur_ray.append(cur_id)
            outer_edge.remove(cur_id)
            if cur_id in corners:
                edge_rays.append(cur_ray)
                cur_ray = [cur_id]
        edge_rays.append(cur_ray + [edge_rays[0][0]])
        self.edge_rays = edge_rays
        return edge_rays

    def find_center_id(self) -> str:
        edge_rays = self.find_outer_edge()
        start_id = edge_rays[0][len(edge_rays[0]) // 2]
        end_id = edge_rays[2][len(edge_rays[2]) // 2]
        path = [start_id]
        bad_ids = {id_ for id_ in self.edges[start_id] if len(self.edges[id_]) <= 3}
        while path[-1] != end_id:
            next_id = next(id_ for id_ in self.edges[path[-1]] if id_ not in bad_ids)
            bad_ids.update({id_ for id_ in self.edges[next_id] if len(self.edges[id_].intersection(bad_ids)) > 0})
            path.append(next_id)
        return path[len(path) // 2]

    @staticmethod
    def get_matrix(v12: complex, v13: complex, u12: complex, u13: complex) -> tuple[complex, complex]:
        # vij = expecetd vectro from id i to j, uij calculated vector from i to j.
        d = u12.real * u13.imag - u13.real * u12.imag
        r1_real = (u13.imag * v12.real - u12.imag * v13.real) / d
        r1_imag = (u13.imag * v12.imag - u12.imag * v13.imag) / d
        r2_real = (u12.real * v13.real - u13.real * v12.real) / d
        r2_imag = (u12.real * v13.imag - u13.real * v12.imag) / d
        return complex(r1_real, r1_imag), complex(r2_real, r2_imag)

    def get_coord_point(self, v1: complex, v2: complex, v3: complex, target_id: str) -> complex:
        edge_rays = self.find_outer_edge()
        # arbitraty orientation, assume edges are (top, right, bottom, left)
        coord = 0 + 0j
        self.coords[edge_rays[0][0]] = coord
        for dir, edge in zip([1, 1j, -1, -1j], edge_rays):
            for id_ in edge:
                if id_ not in self.coords:
                    coord += dir
                    self.coords[id_] = coord
        # now for top edge, move down repeatedly until we hit the bottom edge.
        cur_edge = edge_rays[0][1:-1]
        new_edge = []
        for _ in range(len(edge_rays[1]) - 2):
            cur_edge_set = set(cur_edge)
            for id_ in cur_edge:
                down_id = next(_id for _id in self.edges[id_] if _id not in self.coords and _id not in cur_edge_set)
                new_edge.append(down_id)
                self.coords[down_id] = self.coords[id_] + 1j
            cur_edge = new_edge
            new_edge = []
        z1 = self.coords["1"]
        u12, u13 = self.coords["2"] - z1, self.coords["3"] - z1
        v12, v13 = v2 - v1, v3 - v1
        m1, m2 = self.get_matrix(v12, v13, u12, u13)
        delta = v1 - complex(m1.real * z1.real + m1.imag * z1.imag, m2.real * z1.real + m2.imag * z1.imag)
        z = self.coords[target_id]
        rotated = complex(m1.real * z.real + m1.imag * z.imag, m2.real * z.real + m2.imag * z.imag)
        return rotated + delta


# Solution
test_array = LightArray(load_input(6, "test"))
assert test_array.find_center_id() == "6"
assert test_array.get_coord_point(11 + 20j, 10 + 22j, 12 + 20j, "7") == 12 + 22j
light_array = LightArray(load_input(6, "main"))
print(f"Part 1: {light_array.find_center_id()}")
print(f"Part 2: {light_array.get_coord_point(47+30j, 29+59j, 56+35j, '2026')}")
