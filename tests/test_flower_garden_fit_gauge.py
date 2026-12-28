"""Property tests for flower_garden_fit_gauge: fit steps, lying bores, notch marks, bed contact and separate pieces."""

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

SCAD = os.path.join(REPO_ROOT, "models", "flower_garden_fit_gauge", "flower_garden_fit_gauge.scad")
PITCH = 14
BAR_Y, BAR_WIDTH, BAR_HEIGHT = 28, 14, 14
HANDLE_DEPTH = 10
PAD_Y, PAD_DEPTH = -23, 20
# The lying socket bar on the plate: front face, back face and bore axis height
LYING_Y, LYING_BACK, LYING_AXIS_Z = 40, 56, 7
SOCKET_DEPTH = 14
STEP = 0.2
S = math.sqrt(0.5)
TILT = math.atan(0.5 / 13 * S)

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        defines = {"$fn": "32", **{k: f'"{v}"' if k == "Part" else str(v) for k, v in params.items()}}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def station(i):
    return (i - 2) * PITCH


def edge(tris, at, inside, lo, hi):
    """Distance in [lo, hi] at which contains(at(distance)) stops matching `inside`."""
    for _ in range(20):
        mid = (lo + hi) / 2
        if contains(tris, at(mid)) == inside:
            lo = mid
        else:
            hi = mid
    return lo


def rib_point(i, step, along, radius, side, level):
    """Point on a lying peg's rib; side is -1 or 1 across the bed, level is -1 below the axis."""
    height = (9 + (i - 2) * step) / 2 * S
    return (
        station(i) + side * S * radius,
        -0.15 + along * math.cos(TILT) + level * S * radius * math.sin(TILT),
        height - along * math.sin(TILT) + level * S * radius * math.cos(TILT),
    )


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenFitGaugeTestCase(unittest.TestCase):
    def test_socket_diameters_step_by_fit_step(self):
        for step in (0.1, 0.3):
            tris = render(Fit_Step=step)
            radii = [edge(tris, lambda r: (station(i) + r, BAR_Y, 7), False, 3, 6) for i in range(5)]
            for i in range(5):
                with self.subTest(step=step, socket=i):
                    self.assertAlmostEqual(2 * (radii[i] - radii[2]), (i - 2) * step, delta=0.01)

    def test_lying_bore_diameters_step_by_fit_step(self):
        for step in (0.1, 0.3):
            tris = render(Fit_Step=step)
            radii = [edge(tris, lambda r: (station(i) + r, LYING_Y + 7, LYING_AXIS_Z), False, 3, 6) for i in range(5)]
            for i in range(5):
                with self.subTest(step=step, socket=i):
                    self.assertAlmostEqual(2 * (radii[i] - radii[2]), (i - 2) * step, delta=0.01)

    def test_lying_bore_roof_is_a_flat_bridge_over_a_closed_floor(self):
        tris = render()
        for i in range(5):
            for depth in (1.0, SOCKET_DEPTH - 0.5):
                roof = LYING_AXIS_Z + (9 + (i - 2) * STEP - depth / 13) / 2
                for side in (-1.5, 0, 1.5):
                    x, y = station(i) + side, LYING_Y + depth
                    with self.subTest(socket=i, depth=depth, side=side):
                        self.assertFalse(contains(tris, (x, y, roof - 0.15)), "roof sags into the bore")
                        self.assertTrue(contains(tris, (x, y, roof + 0.15)), "roof is missing")
            with self.subTest(socket=i):
                self.assertTrue(contains(tris, (station(i), LYING_Y + SOCKET_DEPTH + 0.5, LYING_AXIS_Z)), "floor is open")

    def test_peg_diameters_step_by_fit_step(self):
        for step in (0.1, 0.3):
            tris = render(Fit_Step=step)
            radii = [edge(tris, lambda r: rib_point(i, step, 6, r, 1, 1), True, 3, 6) for i in range(5)]
            for i in range(5):
                with self.subTest(step=step, peg=i):
                    self.assertAlmostEqual(2 * (radii[i] - radii[2]), (i - 2) * step, delta=0.01)

    def test_bed_cuts_no_rib_crest(self):
        tris = render()
        self.assertAlmostEqual(min(p[2] for t in tris for p in t), 0, places=4)
        for i in range(5):
            for along in (1, 6, 12):
                radius = (9 + (i - 2) * STEP - along / 13) / 2
                for side in (1, -1):
                    with self.subTest(peg=i, along=along, side=side):
                        self.assertTrue(contains(tris, rib_point(i, STEP, along, radius - 0.1, side, -1)), "crest is cut")
                        x, y, _ = rib_point(i, STEP, along, radius - 0.15, side, -1)
                        self.assertTrue(contains(tris, (x, y, 0.15)), "lower rib does not reach the bed")

    def test_notch_count_marks_each_station(self):
        tris = render()
        faces = (
            ("socket", BAR_Y - BAR_WIDTH / 2 + 0.4, 7),
            ("lying socket", LYING_BACK - 0.4, LYING_AXIS_Z),
            ("peg", -HANDLE_DEPTH + 0.4, 4),
            ("upright peg", PAD_Y - PAD_DEPTH / 2 + 0.4, 1),
        )
        for name, y, z in faces:
            for i in range(5):
                xs = [station(i) - 5 + k * 0.1 + 0.05 for k in range(100)]
                open_ = [not contains(tris, (x, y, z)) for x in xs]
                notches = sum(o and not p for o, p in zip(open_, [False] + open_))
                with self.subTest(body=name, station=i):
                    self.assertEqual(notches, i + 1)

    def test_each_bar_and_peg_is_a_separate_piece(self):
        self.assertEqual(shell_count(render()), 12)

    def test_lying_sockets_part_is_the_bar_alone_on_the_bed(self):
        tris = render(Part="lying_sockets")
        self.assertEqual(shell_count(tris), 1)
        self.assertAlmostEqual(min(p[2] for t in tris for p in t), 0, places=4)


if __name__ == "__main__":
    unittest.main()
