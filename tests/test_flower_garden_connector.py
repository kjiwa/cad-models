"""Property tests for flower_garden_connector: one flat piece per part, mouth faces, socket walls and refusals."""

import json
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

MODEL_DIR = os.path.join(REPO_ROOT, "models", "flower_garden_connector")
SCAD = os.path.join(MODEL_DIR, "flower_garden_connector.scad")

THICKNESS = 14
AXIS_Z = THICKNESS / 2
SOCKET_DEPTH = 14
MOUTH = 9
STEM_LENGTH = 60

# Parameters and the angle of each socket leg from +Y toward +X, in degrees.
CASES = [
    ({"Part": "extender"}, [0]),
    ({"Part": "elbow"}, [30]),
    ({"Part": "splitter"}, [30, -30]),
    ({"Part": "splitter", "Branch_Count": 3}, [60, 0, -60]),
]

# Shortest accepted stems and the widest angles.
LIMITS = [
    {"Part": "extender", "Stem_Length": 16},
    {"Part": "elbow", "Stem_Length": 32, "Bend_Angle": 90},
    {"Part": "splitter", "Stem_Length": 50, "Branch_Angle": 80},
    {"Part": "splitter", "Stem_Length": 57, "Branch_Count": 3},
    {"Part": "splitter", "Stem_Length": 48, "Branch_Angle": 90, "Branch_Count": 3},
]

REFUSED = [
    ({"Part": "extender", "Stem_Length": 15}, "Stem_Length"),
    ({"Part": "elbow", "Stem_Length": 31}, "Stem_Length"),
    ({"Part": "splitter", "Stem_Length": 55}, "Stem_Length"),
    ({"Part": "splitter", "Stem_Length": 49, "Branch_Angle": 80}, "Stem_Length"),
    ({"Part": "elbow", "Bend_Angle": 100}, "Bend_Angle"),
    ({"Part": "splitter", "Branch_Count": 4}, "Branch_Count"),
    ({"Part": "splitter", "Branch_Angle": 50, "Stem_Length": 120}, "Branch_Angle"),
]

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        defines = {"$fn": "32", **{k: f'"{v}"' if isinstance(v, str) else str(v) for k, v in params.items()}}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def presets():
    with open(os.path.join(MODEL_DIR, "flower_garden_connector.json"), encoding="utf-8") as f:
        return json.load(f)["parameterSets"]


def at(angle, depth, side=0, z=AXIS_Z, length=STEM_LENGTH):
    """Point at a depth behind a mouth face, offset sideways from the socket axis."""
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    reach = length / 2 - depth
    return (reach * s + side * c, length / 2 + reach * c - side * s, z)


def bore_radius(depth):
    return (MOUTH - depth / 13) / 2


def bounds(tris):
    axes = list(zip(*[p for t in tris for p in t]))
    return [f(a) for a in axes for f in (min, max)]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenConnectorTestCase(unittest.TestCase):
    def assertOnePieceOnTheBed(self, tris):
        zs = [p[2] for t in tris for p in t]
        self.assertEqual(shell_count(tris), 1)
        self.assertAlmostEqual(min(zs), 0, places=3)
        self.assertAlmostEqual(max(zs), THICKNESS, delta=0.01)

    def test_each_part_is_one_flat_piece_on_the_bed(self):
        for params in [p for p, _ in CASES] + LIMITS:
            with self.subTest(**params):
                self.assertOnePieceOnTheBed(render(**params))

    def test_stem_length_places_the_mouth_faces(self):
        for params, angles in CASES:
            for length in (STEM_LENGTH, 80):
                tris = render(**params) if length == STEM_LENGTH else render(**params, Stem_Length=length)
                for angle in angles:
                    for side in (-5.2, 5.2):
                        with self.subTest(**params, length=length, angle=angle, side=side):
                            self.assertTrue(contains(tris, at(angle, 0.1, side, length=length)), "mouth face is short")
                            self.assertFalse(contains(tris, at(angle, -0.3, side, length=length)), "mouth face is proud")

    def test_sockets_have_walls_and_a_floor(self):
        for params, angles in CASES:
            tris = render(**params)
            for angle in angles:
                for depth in (0.5, SOCKET_DEPTH - 0.5):
                    for side in (-6.4, 6.4):
                        with self.subTest(**params, angle=angle, depth=depth, side=side):
                            self.assertTrue(contains(tris, at(angle, depth, side)), "wall is thin")
                with self.subTest(**params, angle=angle):
                    self.assertTrue(contains(tris, at(angle, SOCKET_DEPTH + 1.9)), "floor is thin")

    def test_socket_roof_is_a_flat_bridge_at_the_bore_radius(self):
        for params, angles in CASES:
            tris = render(**params)
            for angle in angles:
                for depth in (1.0, SOCKET_DEPTH - 0.5):
                    for side in (-1.5, 0, 1.5):
                        roof = AXIS_Z + bore_radius(depth)
                        with self.subTest(**params, angle=angle, depth=depth, side=side):
                            self.assertFalse(contains(tris, at(angle, depth, side, roof - 0.15)), "roof sags")
                            self.assertTrue(contains(tris, at(angle, depth, side, roof + 0.15)), "roof is missing")

    def test_touch_corners_are_rounded(self):
        for params, angles in CASES:
            tris = render(**params)
            for angle in angles:
                for side in (-6.8, 6.8):
                    with self.subTest(**params, angle=angle, side=side):
                        self.assertFalse(contains(tris, at(angle, 0.2, side)), "end face corner is sharp")

    def test_valley_between_branches_is_filled(self):
        # The side walls of branches 60 apart meet 14 past the junction.
        self.assertTrue(contains(render(Part="splitter"), (0, STEM_LENGTH / 2 + 14.5, AXIS_Z)))

    def test_peg_root_is_joined_to_the_body_above_the_axis(self):
        for params, _ in CASES:
            tris = render(**params)
            for z in (4.5, 6.0):
                with self.subTest(**params, z=z):
                    self.assertTrue(contains(tris, (0, -0.03, z)), "slot between the peg root and the body")

    def test_branch_count_sets_the_sockets(self):
        for params, angles in CASES[2:]:
            tris = render(**params)
            for angle in angles:
                with self.subTest(**params, angle=angle):
                    self.assertFalse(contains(tris, at(angle, 7)), "bore is closed")
        self.assertFalse(contains(render(Part="splitter"), at(0, 3, 5.5)), "a third branch with a count of 2")
        self.assertTrue(contains(render(Part="splitter", Branch_Count=3), at(0, 3, 5.5)), "no middle branch")

    def test_unbent_elbow_is_the_extender(self):
        elbow, extender = bounds(render(Part="elbow", Bend_Angle=0)), bounds(render(Part="extender"))
        for a, b in zip(elbow, extender):
            self.assertAlmostEqual(a, b, places=2)

    def test_presets_render_as_one_piece(self):
        self.assertEqual(set(presets()), {"Elbow", "Splitter"})
        for name, params in presets().items():
            with self.subTest(preset=name):
                self.assertOnePieceOnTheBed(render(**params))

    def test_out_of_range_values_are_refused(self):
        for params, name in REFUSED:
            with self.subTest(**params), self.assertRaisesRegex(RuntimeError, f"Assertion.*{name}"):
                render(**params)


if __name__ == "__main__":
    unittest.main()
