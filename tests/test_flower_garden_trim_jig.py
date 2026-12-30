"""Property tests for flower_garden_trim_jig: reference face, stem channel, rim stop, cone and refusals."""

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

SCAD = os.path.join(REPO_ROOT, "models", "flower_garden_trim_jig", "flower_garden_trim_jig.scad")

TRIM_LENGTH, STEM_DIAMETER = 31.5, 10
FOOT_THICKNESS, FOOT_WIDTH, HEIGHT = 6, 40, 34
AXIS_HEIGHT = 17
CHANNEL_CLEARANCE = 0.3
STOP_WIDTH, STOP_THICKNESS = 10, 8
CONE_DIAMETER, CONE_HEIGHT = 8.7, 2
MOUTH = 9
ENVELOPE = 12
TOL = 0.1

REFUSED = [
    ({"Trim_Length": 8}, "Trim_Length"),
    ({"Stem_Diameter": 0}, "Stem_Diameter"),
    ({"Stem_Diameter": -1}, "Stem_Diameter"),
    ({"Stem_Diameter": 28}, "Stem_Diameter"),
    ({"Stem_Diameter": 13}, "clear the beam"),
]

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        defines = {"$fn": "64", **{k: str(v) for k, v in params.items()}}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def around_axis(x, radius):
    return [(x, radius * math.cos(math.radians(d)), AXIS_HEIGHT + radius * math.sin(math.radians(d))) for d in range(0, 360, 45)]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenTrimJigTestCase(unittest.TestCase):
    def assertSolid(self, tris, points, message):
        for p in points:
            self.assertTrue(contains(tris, p), f"{message} at {p}")

    def assertEmpty(self, tris, points, message):
        for p in points:
            self.assertFalse(contains(tris, p), f"{message} at {p}")

    def test_jig_is_one_part_on_the_bed_ending_at_the_reference_face(self):
        tris = render()
        points = [p for t in tris for p in t]
        self.assertEqual(shell_count(tris), 1)
        bounds = [(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)]
        for (low, high), (want_low, want_high) in zip(bounds, [(0, TRIM_LENGTH + STOP_THICKNESS), (-FOOT_WIDTH / 2, FOOT_WIDTH / 2), (0, HEIGHT)]):
            self.assertAlmostEqual(low, want_low, delta=0.01)
            self.assertAlmostEqual(high, want_high, delta=0.01)

    def test_reference_face_is_flat_except_at_the_bed_edge(self):
        tris = render()
        edge = FOOT_WIDTH / 2 - TOL
        self.assertSolid(tris, [(TOL, y, z) for y in (-edge, edge) for z in (1.0, HEIGHT - TOL)], "face is cut back")
        self.assertEmpty(tris, [(0.1, y, 0.1) for y in (-10, 0, 10)], "bed edge is sharp")

    def test_channel_is_open_to_the_top_and_walled(self):
        tris = render()
        radius = (STEM_DIAMETER + CHANNEL_CLEARANCE) / 2
        for x in (1.0, FOOT_THICKNESS / 2, FOOT_THICKNESS - TOL):
            self.assertEmpty(tris, [(x, 0, z) for z in (AXIS_HEIGHT, AXIS_HEIGHT + 6, HEIGHT - TOL)], "channel is closed")
            self.assertEmpty(tris, [(x, side * (radius - TOL), z) for side in (1, -1) for z in (AXIS_HEIGHT, HEIGHT - 1)], "channel is tight")
            self.assertEmpty(tris, [(x, 0, AXIS_HEIGHT - radius + TOL)], "channel is shallow")
            self.assertSolid(tris, [(x, side * (radius + TOL), z) for side in (1, -1) for z in (AXIS_HEIGHT, HEIGHT - 1)], "channel is loose")
            self.assertSolid(tris, [(x, 0, AXIS_HEIGHT - radius - TOL)], "channel is deep")

    def test_stem_lies_clear_from_foot_to_stop(self):
        tris = render()
        length = TRIM_LENGTH - FOOT_THICKNESS - 2 * TOL
        for i in range(6):
            x = FOOT_THICKNESS + TOL + length * i / 5
            self.assertEmpty(tris, around_axis(x, ENVELOPE / 2 - TOL), "stem is blocked")
        self.assertSolid(tris, [((FOOT_THICKNESS + TRIM_LENGTH) / 2, 0, 1.0)], "no beam")

    def test_stop_face_is_at_the_trim_length(self):
        rim = MOUTH / 2 + 0.25
        for trim in (TRIM_LENGTH, 25):
            tris = render(Trim_Length=trim)
            probes = [(y, z) for _, y, z in around_axis(0, rim) if abs(y) < STOP_WIDTH / 2]
            with self.subTest(trim=trim):
                self.assertSolid(tris, [(trim + TOL, y, z) for y, z in probes], "stop face is missing")
                self.assertEmpty(tris, [(trim - TOL, y, z) for y, z in probes], "stop face is proud")

    def test_cone_enters_the_socket_mouth(self):
        tris = render()
        for depth in (0.25, CONE_HEIGHT - 0.25):
            radius = CONE_DIAMETER / 2 - depth
            with self.subTest(depth=depth):
                self.assertSolid(tris, around_axis(TRIM_LENGTH - depth, radius - TOL), "cone is small")
                self.assertEmpty(tris, around_axis(TRIM_LENGTH - depth, radius + TOL), "cone is large")
        self.assertEmpty(tris, [(TRIM_LENGTH - CONE_HEIGHT - TOL, 0, AXIS_HEIGHT)], "cone is long")

    def test_unusable_sizes_are_refused(self):
        for params, name in REFUSED:
            with self.subTest(**params), self.assertRaisesRegex(RuntimeError, f"Assertion.*{name}"):
                render(**params)


if __name__ == "__main__":
    unittest.main()
