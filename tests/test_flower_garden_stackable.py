"""Property tests for flower_garden_stackable: head outlines, grooves, sockets, column, peg shoulder and refusals."""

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

MODEL_DIR = os.path.join(REPO_ROOT, "models", "flower_garden_stackable")
SCAD = os.path.join(MODEL_DIR, "flower_garden_stackable.scad")

STACK_PITCH, PEG_LENGTH, SOCKET_DEPTH = 25, 13, 14
HEIGHT = STACK_PITCH + PEG_LENGTH
HEAD_THICKNESS = 3
EDGE_ROUNDING = 1.4
HUB_RADIUS = 10
HOLE_PITCH = 30
PLATFORM_DIAMETER = 79.8
INSIDE_RADIUS = 2
HEAD = 72

STYLES = [{}, {"Style": "leaf"}, {"Style": "platform"}]
PLATFORM = {"Style": "platform"}

# Parameters and the lobe count, at the widest and narrowest heads and both ends of each slider.
LOBED = [
    ({}, 6),
    ({"Petal_Count": 4}, 4),
    ({"Petal_Count": 8, "Head_Diameter": 66}, 8),
    ({"Style": "leaf"}, 2),
    ({"Style": "leaf", "Leaf_Count": 3}, 3),
    ({"Style": "leaf", "Leaf_Count": 4, "Head_Diameter": 66}, 4),
]

REFUSED = [
    ({"Head_Diameter": 65}, "Head_Diameter"),
    ({"Style": "leaf", "Head_Diameter": 65}, "Head_Diameter"),
    ({"Petal_Count": 3}, "Petal_Count"),
    ({"Style": "leaf", "Leaf_Count": 5}, "Leaf_Count"),
]

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        defines = {"$fn": "32", **{k: f'"{v}"' if isinstance(v, str) else str(v) for k, v in params.items()}}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def presets():
    with open(os.path.join(MODEL_DIR, "flower_garden_stackable.json"), encoding="utf-8") as f:
        return json.load(f)["parameterSets"]


def polar(radius, degrees, z):
    a = math.radians(degrees)
    return (radius * math.cos(a), radius * math.sin(a), z)


def around(center, radius, degrees, z):
    x, y, _ = polar(radius, degrees, z)
    return (center[0] + x, center[1] + y, z)


def outer_holes():
    return [polar(HOLE_PITCH, 60 * i, 0) for i in range(6)]


def extent(tris):
    return 2 * max(math.hypot(p[0], p[1]) for t in tris for p in t)


def lobes(tris, radius):
    """Solid runs around a circle at mid head thickness."""
    solid = [contains(tris, polar(radius, i / 2 + 0.13, HEAD_THICKNESS / 2)) for i in range(720)]
    return sum(here and not before for before, here in zip(solid[-1:] + solid[:-1], solid))


def outline(tris):
    """Vertices of the vertical part of the head's side wall, ordered around the axis."""
    points = {
        (round(p[0], 4), round(p[1], 4))
        for t in tris
        for p in t
        if abs(p[2] - EDGE_ROUNDING) < 0.001 and math.hypot(p[0], p[1]) > HUB_RADIUS - 0.5
    }
    return sorted(points, key=lambda p: math.atan2(p[1], p[0]))


def spaced(points, step):
    kept = [points[0]]
    for p in points[1:]:
        if math.dist(p, kept[-1]) >= step:
            kept.append(p)
    return kept


def tightest_inside_radius(points):
    """Smallest circle through three neighbors where the counterclockwise outline turns outward."""
    tightest = math.inf
    for a, b, c in zip(points[-1:] + points[:-1], points, points[1:] + points[:1]):
        turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if turn < -1e-6:
            tightest = min(tightest, math.dist(a, b) * math.dist(b, c) * math.dist(c, a) / (2 * -turn))
    return tightest


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenStackableTestCase(unittest.TestCase):
    def assertOneUprightPiece(self, tris):
        zs = [p[2] for t in tris for p in t]
        self.assertEqual(shell_count(tris), 1)
        self.assertAlmostEqual(min(zs), 0, places=3)
        self.assertAlmostEqual(max(zs), HEIGHT, delta=0.01)

    def test_each_style_and_preset_is_one_piece_on_the_bed(self):
        self.assertEqual(set(presets()), {"Leaf", "Platform"})
        for params in STYLES + list(presets().values()) + [p for p, _ in LOBED]:
            with self.subTest(**params):
                self.assertOneUprightPiece(render(**params))

    def test_head_diameter_is_the_extent(self):
        for style in ("flower", "leaf"):
            for diameter in (66, HEAD, 100):
                params = {"Style": style, "Head_Diameter": diameter}
                with self.subTest(**params):
                    self.assertAlmostEqual(extent(render(**params)), diameter, delta=0.1)
        self.assertAlmostEqual(extent(render(**PLATFORM)), PLATFORM_DIAMETER, delta=0.1)

    def test_counts_set_the_lobes(self):
        for params, count in LOBED:
            outer = params.get("Head_Diameter", HEAD) / 2
            radius = (HUB_RADIUS + outer) / 2 if params.get("Style") == "leaf" else 0.9 * outer
            with self.subTest(**params):
                self.assertEqual(lobes(render(**params), radius), count)

    def test_inside_corners_are_rounded(self):
        for params, _ in LOBED:
            with self.subTest(**params):
                points = spaced(outline(render(**params)), 0.8)
                self.assertGreaterEqual(tightest_inside_radius(points), INSIDE_RADIUS * 0.9)

    def test_center_socket_has_walls_and_a_floor(self):
        for params in STYLES:
            tris = render(**params)
            with self.subTest(**params):
                for z in (0.3, 7, SOCKET_DEPTH - 0.3):
                    self.assertFalse(contains(tris, (0, 0, z)), f"bore is closed at {z}")
                for z in (HEAD_THICKNESS / 2, 7, SOCKET_DEPTH - 0.3):
                    for degrees in range(15, 360, 90):
                        self.assertTrue(contains(tris, polar(6.0, degrees, z)), f"wall is thin at {z}")
                for z in (SOCKET_DEPTH + 0.3, 20, STACK_PITCH - 0.3):
                    for radius in (0, 3, 6):
                        self.assertTrue(contains(tris, polar(radius, 15, z)), f"column is hollow at {z}")

    def test_shoulder_ring_is_flat_at_the_stack_pitch(self):
        for params in STYLES:
            tris = render(**params)
            for radius in (5.0, 5.5, 6.0):
                for degrees in range(15, 360, 45):
                    with self.subTest(**params, radius=radius, degrees=degrees):
                        self.assertTrue(contains(tris, polar(radius, degrees, STACK_PITCH - 0.05)), "ring is low")
                        self.assertFalse(contains(tris, polar(radius, degrees, STACK_PITCH + 0.05)), "ring is proud")

    def test_platform_has_six_through_sockets_in_bosses(self):
        tris = render(**PLATFORM)
        for hole in outer_holes():
            with self.subTest(hole=hole):
                for z in (0.3, 7, SOCKET_DEPTH - 0.1, SOCKET_DEPTH + 0.2):
                    self.assertFalse(contains(tris, (hole[0], hole[1], z)), f"bore is closed at {z}")
                for z in (HEAD_THICKNESS / 2, 7, SOCKET_DEPTH - 0.6):
                    for degrees in range(15, 360, 45):
                        self.assertTrue(contains(tris, around(hole, 6.0, degrees, z)), f"wall is thin at {z}")

    def test_platform_boss_fillets_stay_on_the_plate(self):
        tris = render(**PLATFORM)
        for hole in range(6):
            with self.subTest(hole=hole):
                foot = polar(HOLE_PITCH + 6.5 + 0.2, 60 * hole, HEAD_THICKNESS + 0.2)
                under = polar(HOLE_PITCH + 6.5 + 1.8, 60 * hole, HEAD_THICKNESS - 0.1)
                self.assertTrue(contains(tris, foot), "no fillet")
                self.assertTrue(contains(tris, under), "fillet overhangs the rounded plate edge")

    def test_grooves_cut_the_bed_face_only(self):
        for params, count in LOBED:
            tris = render(**params)
            outer = params.get("Head_Diameter", HEAD) / 2
            for i in range(count):
                degrees = i * 360 / count
                with self.subTest(**params, degrees=degrees):
                    for radius in (7.2, outer - 5):
                        self.assertFalse(contains(tris, polar(radius, degrees, 0.3)), f"no groove at {radius}")
                        self.assertTrue(contains(tris, polar(radius, degrees, 0.9)), f"groove is deep at {radius}")
                        self.assertTrue(contains(tris, polar(radius, degrees, HEAD_THICKNESS - 0.3)), "upper face is cut")
                    self.assertTrue(contains(tris, polar(5.8, degrees, 0.3)), "groove reaches the socket")
                    self.assertTrue(contains(tris, polar(outer - 3, degrees, 0.3)), "groove reaches the tip")

    def test_out_of_range_values_are_refused(self):
        for params, name in REFUSED:
            with self.subTest(**params), self.assertRaisesRegex(RuntimeError, f"Assertion.*{name}"):
                render(**params)


if __name__ == "__main__":
    unittest.main()
