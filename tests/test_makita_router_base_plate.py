"""Property tests for makita_router_base_plate: opening, screw holes with head recesses, flat edge, and size."""

import os
import shutil
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
sys.path.insert(0, os.path.dirname(__file__))

from geometry_fingerprint import fingerprint, render_triangles  # noqa: E402
from mesh_probe import contains  # noqa: E402

PLATE_SCAD = os.path.join(REPO_ROOT, "models", "makita_router_base_plate", "makita_router_base_plate.scad")
DIAMETER = 88.9
FLAT = 39.25
THICKNESS = 6.0
OPENING_RADIUS = 37 / 2
HOLE_RADIUS = 4.5 / 2
HEAD_RADIUS = 8.5 / 2
SCREWS = ((27, -19), (-27, -19), (28, 26), (-28, 26))
FAST = {"$fn": "32"}

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        _cache[key] = render_triangles(
            PLATE_SCAD, {**FAST, **{k: str(v) for k, v in params.items()}}, openscadpath=os.path.join(REPO_ROOT, "lib")
        )
    return _cache[key]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class MakitaRouterBasePlateTestCase(unittest.TestCase):
    def test_bounding_box_is_diameter_by_flat_to_far_edge_by_thickness(self):
        size = fingerprint(render())["bbox_size_mm"]
        for got, want in zip(size, (DIAMETER, DIAMETER / 2 + FLAT, THICKNESS)):
            self.assertAlmostEqual(got, want, delta=0.05)

    def test_opening_matches_its_diameter(self):
        tris = render()
        self.assertFalse(contains(tris, (OPENING_RADIUS - 0.3, 0, THICKNESS / 2)), "opening is too small")
        self.assertTrue(contains(tris, (OPENING_RADIUS + 0.3, 0, THICKNESS / 2)), "opening is too large")

    def test_screw_axes_are_empty_through_the_plate(self):
        tris = render()
        for x, y in SCREWS:
            for z in (0.3, THICKNESS / 2, THICKNESS - 0.3):
                self.assertFalse(contains(tris, (x, y, z)), f"hole at ({x}, {y}) is blocked at z={z}")
            self.assertTrue(contains(tris, (x + HOLE_RADIUS + 0.3, y, THICKNESS - 0.3)), f"hole at ({x}, {y}) is too wide")

    def test_head_recess_is_open_at_the_workpiece_face_and_closed_at_the_top(self):
        tris = render()
        for x, y in SCREWS:
            point = (x + HEAD_RADIUS - 0.2, y)
            self.assertFalse(contains(tris, (*point, 1.0)), f"head recess at ({x}, {y}) is missing")
            self.assertTrue(contains(tris, (*point, THICKNESS - 0.5)), f"head recess at ({x}, {y}) reaches the top")

    def test_flat_edge_is_cut_at_flat_distance(self):
        tris = render()
        self.assertTrue(contains(tris, (0, -FLAT + 0.3, THICKNESS / 2)), "flat is cut too deep")
        self.assertFalse(contains(tris, (0, -FLAT - 0.3, THICKNESS / 2)), "flat is missing")
        self.assertTrue(contains(render(Flat_Distance=0), (0, -FLAT - 0.3, THICKNESS / 2)), "zero keeps the flat")

    def test_flat_beyond_the_plate_leaves_the_far_edge_round(self):
        tris = render(Flat_Distance=50)
        self.assertTrue(contains(tris, (0, DIAMETER / 2 - 1.5, THICKNESS / 2)), "far edge is cut flat")

    def test_invalid_parameters_are_rejected(self):
        cases = (
            ({"Opening_Diameter": 60}, "nearest screw head"),
            ({"Edge_Chamfer": -2}, "must not be negative"),
            ({"Screw_Head_Recess": -1}, "must not be negative"),
            ({"Flat_Distance": 23.25}, "inside the flat"),
            ({"Plate_Diameter": 85}, "inside Plate_Diameter"),
        )
        for params, message in cases:
            with self.subTest(params=params):
                with self.assertRaises(RuntimeError) as ctx:
                    render(**params)
                self.assertIn(message, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
