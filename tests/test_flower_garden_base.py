"""Property tests for flower_garden_base: tile size, solid body, hole grid, peg seating depth and refusals."""

import math
import os
import shutil
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
sys.path.insert(0, os.path.dirname(__file__))

from geometry_fingerprint import render_triangles  # noqa: E402
from mesh_probe import contains, shell_count  # noqa: E402

SCAD = os.path.join(REPO_ROOT, "models", "flower_garden_base", "flower_garden_base.scad")

PITCH = 30
HEIGHT = 12
SHOULDER, TIP, PEG_LENGTH = 9, 8, 13
CORNER_RADIUS = 8
TOL = 0.1

# Columns and rows: the default, the smallest accepted tiles, and the largest
GRIDS = [(3, 3), (2, 2), (3, 1), (1, 3), (6, 6)]

REFUSED = [
    ({"Columns": 1, "Rows": 1}, "Columns"),
    ({"Columns": 2, "Rows": 1}, "Columns"),
    ({"Columns": 1, "Rows": 2}, "Columns"),
]

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        defines = {"$fn": "32", **{k: str(v) for k, v in params.items()}}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def grid(columns, rows):
    return {"Columns": columns, "Rows": rows}


def holes(columns, rows):
    return [((i - (columns - 1) / 2) * PITCH, (j - (rows - 1) / 2) * PITCH) for i in range(columns) for j in range(rows)]


def peg_radius(distance):
    """Radius across the ribs of one of the set's pegs, at a distance from its shoulder."""
    return (SHOULDER - (SHOULDER - TIP) * distance / PEG_LENGTH) / 2


def bore_radius(depth):
    """A peg stops in the hole with its tip level with the underside, so the tile stays flat on a table."""
    return peg_radius(PEG_LENGTH - HEIGHT + depth)


def ring(center, radius, z):
    return [(center[0] + radius * math.cos(math.radians(d)), center[1] + radius * math.sin(math.radians(d)), z) for d in range(15, 360, 45)]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenBaseTestCase(unittest.TestCase):
    def test_each_grid_is_one_tile_on_the_bed(self):
        for columns, rows in GRIDS:
            tris = render(**grid(columns, rows))
            points = [p for t in tris for p in t]
            with self.subTest(columns=columns, rows=rows):
                self.assertEqual(shell_count(tris), 1)
                for axis, size in enumerate((columns * PITCH, rows * PITCH)):
                    self.assertAlmostEqual(min(p[axis] for p in points), -size / 2, delta=0.01)
                    self.assertAlmostEqual(max(p[axis] for p in points), size / 2, delta=0.01)
                self.assertAlmostEqual(min(p[2] for p in points), 0, places=3)
                self.assertAlmostEqual(max(p[2] for p in points), HEIGHT, delta=0.01)

    def test_holes_run_through_on_the_grid(self):
        for columns, rows in GRIDS:
            tris = render(**grid(columns, rows))
            for hole in holes(columns, rows):
                with self.subTest(columns=columns, rows=rows, hole=hole):
                    for z in (0.3, HEIGHT / 2, HEIGHT - 0.3):
                        self.assertFalse(contains(tris, (hole[0], hole[1], z)), f"hole is closed at {z}")

    def test_a_peg_stops_level_with_the_underside(self):
        self.assertAlmostEqual(bore_radius(HEIGHT), TIP / 2)
        tris = render()
        for hole in holes(3, 3):
            for depth in (1.0, HEIGHT / 2, HEIGHT - 0.5):
                with self.subTest(hole=hole, depth=depth):
                    radius = bore_radius(depth)
                    for p in ring(hole, radius - TOL, depth):
                        self.assertFalse(contains(tris, p), "bore is tight")
                    for p in ring(hole, radius + TOL, depth):
                        self.assertTrue(contains(tris, p), "bore is loose")

    def test_socket_fit_moves_the_bore(self):
        tris = render(Socket_Fit=0.4)
        radius = bore_radius(HEIGHT / 2) + 0.2
        for p in ring((0, 0), radius - TOL, HEIGHT / 2):
            self.assertFalse(contains(tris, p), "bore is tight")
        for p in ring((0, 0), radius + TOL, HEIGHT / 2):
            self.assertTrue(contains(tris, p), "bore is loose")

    def test_tile_is_solid_between_the_holes(self):
        tris = render()
        for z in (0.3, HEIGHT / 2, HEIGHT - 0.3):
            for x in (-PITCH / 2, PITCH / 2):
                for y in (-PITCH, -PITCH / 2, 0, PITCH / 2, PITCH):
                    with self.subTest(z=z, x=x, y=y):
                        self.assertTrue(contains(tris, (x, y, z)), "tile is hollow")
                        self.assertTrue(contains(tris, (y, x, z)), "tile is hollow")

    def test_corners_are_rounded(self):
        for columns, rows in GRIDS:
            tris = render(**grid(columns, rows))
            center = (columns * PITCH / 2 - CORNER_RADIUS, rows * PITCH / 2 - CORNER_RADIUS)
            step = math.sqrt(0.5)
            for sx in (1, -1):
                for sy in (1, -1):
                    at = lambda r: (sx * (center[0] + r * step), sy * (center[1] + r * step), HEIGHT / 2)  # noqa: E731
                    with self.subTest(columns=columns, rows=rows, corner=(sx, sy)):
                        self.assertTrue(contains(tris, at(CORNER_RADIUS - TOL)), "corner is cut back")
                        self.assertFalse(contains(tris, at(CORNER_RADIUS + TOL)), "corner is sharp")

    def test_tiles_that_fit_the_small_parts_cylinder_are_refused(self):
        for params, name in REFUSED:
            with self.subTest(**params), self.assertRaisesRegex(RuntimeError, f"Assertion.*{name}"):
                render(**params)


if __name__ == "__main__":
    unittest.main()
