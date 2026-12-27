"""Property tests for flower_garden_insert: screw-held peg, collar, socket bushing, presets and limits."""

import json
import os
import shutil
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
sys.path.insert(0, os.path.dirname(__file__))

from geometry_fingerprint import fingerprint, render_triangles  # noqa: E402
from mesh_probe import contains, shell_count  # noqa: E402

MODEL_DIR = os.path.join(REPO_ROOT, "models", "flower_garden_insert")
SCAD = os.path.join(MODEL_DIR, "flower_garden_insert.scad")
PEG_LENGTH = 13
COLLAR, DISC, DISC_RADIUS = 8, 1.6, 6.5
BORE, FLARE = 9.2, 1
PILOT_RADIUS = 2.9 * 0.85 / 2
PILOT_DEPTH = 10.5 + 1
HEIGHT = COLLAR + DISC + PEG_LENGTH

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        _cache[key] = render_triangles(
            SCAD, {"$fn": "32", **{k: str(v) for k, v in params.items()}}, openscadpath=os.path.join(REPO_ROOT, "lib")
        )
    return _cache[key]


def preset(name):
    with open(os.path.join(MODEL_DIR, "flower_garden_insert.json"), encoding="utf-8") as f:
        params = json.load(f)["parameterSets"][name]
    return render(**{k: f'"{v}"' if k == "Part" else v for k, v in params.items()})


def size(tris):
    return fingerprint(tris)["bbox_size_mm"]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenInsertTestCase(unittest.TestCase):
    def test_default_is_a_full_length_peg_in_one_piece(self):
        tris = render()
        self.assertAlmostEqual(size(tris)[2], HEIGHT, delta=0.01)
        self.assertEqual(shell_count(tris), 2, "expected the outer surface and the pilot hole sealed by the seat skin")

    def test_pilot_hole_runs_from_the_seat_skin_and_stops_short_of_the_tip(self):
        tris = render()
        self.assertTrue(contains(tris, (0, 0, COLLAR + 0.1)), "seat skin is missing")
        self.assertFalse(contains(render(Collar_Depth=0), (0, 0, 0.05)), "wood peg hole is blocked")
        for z in (COLLAR + 0.3, COLLAR + DISC + 0.1, COLLAR + PILOT_DEPTH - 0.2):
            with self.subTest(z=z):
                for x in (0, PILOT_RADIUS - 0.1):
                    self.assertFalse(contains(tris, (x, 0, z)), "pilot hole is blocked")
                self.assertTrue(contains(tris, (PILOT_RADIUS + 0.1, 0, z)), "pilot hole is too wide")
        for z in (COLLAR + PILOT_DEPTH + 0.2, HEIGHT - 0.6):
            self.assertTrue(contains(tris, (0, 0, z)), "peg tip is open")

    def test_pilot_depth_follows_the_screw_protrusion(self):
        tris = render(Screw_Protrusion=8)
        self.assertFalse(contains(tris, (0, 0, COLLAR + 8.8)), "pilot hole is short")
        self.assertTrue(contains(tris, (0, 0, COLLAR + 9.2)), "pilot hole is deep")

    def test_collar_bore_grips_the_stem(self):
        tris = render()
        for z in (1, COLLAR - 0.3):
            radius = (BORE + FLARE * (COLLAR - z) / COLLAR) / 2
            self.assertFalse(contains(tris, (radius - 0.1, 0, z)), "bore is tight")
            self.assertTrue(contains(tris, (radius + 0.1, 0, z)), "bore is loose")
        self.assertTrue(contains(tris, (3, 0, COLLAR + 0.3)), "stem seat is missing")
        self.assertFalse(contains(tris, (DISC_RADIUS + 0.15, 0, 4)), "collar is wider than the disc")

    def test_collar_bore_is_straight_without_flare(self):
        tris = render(Collar_Flare=0)
        for z in (1, COLLAR - 0.3):
            with self.subTest(z=z):
                self.assertFalse(contains(tris, (BORE / 2 - 0.1, 0, z)), "bore is tight")
                self.assertTrue(contains(tris, (BORE / 2 + 0.1, 0, z)), "bore is loose")

    def test_wood_peg_has_no_collar(self):
        for tris in (render(Collar_Depth=0), preset("Wood_Peg")):
            self.assertEqual(shell_count(tris), 1)
            self.assertAlmostEqual(size(tris)[2], DISC + PEG_LENGTH, delta=0.01)
            self.assertAlmostEqual(size(tris)[0], 2 * DISC_RADIUS, delta=0.1)
            self.assertTrue(contains(tris, (DISC_RADIUS - 0.1, 0, 0.05)), "wood face is not flat to the edge")
            self.assertFalse(contains(tris, (DISC_RADIUS - 0.05, 0, DISC - 0.05)), "disc edge is square")

    def test_wood_socket_bushing_flange_and_bore(self):
        tris = preset("Wood_Socket")
        self.assertEqual(shell_count(tris), 1)
        self.assertAlmostEqual(size(tris)[0], 16, delta=0.1)
        self.assertAlmostEqual(size(tris)[2], 15, delta=0.01)
        self.assertTrue(contains(tris, (0, 0, 14.5)), "bushing has no floor")
        self.assertFalse(contains(tris, (0, 0, 13.8)), "bore is short")
        radius = (12.7 - 0.2) / 2
        self.assertTrue(contains(tris, (radius - 0.15, 0, 7)), "bushing is narrow")
        self.assertFalse(contains(tris, (radius + 0.15, 0, 7)), "bushing does not fit the hole")
        self.assertTrue(contains(tris, (7.8, 0, 0.6)), "flange is missing")
        self.assertFalse(contains(tris, (7.8, 0, 1.4)), "flange is thick")
        self.assertFalse(contains(tris, (7.95, 0, 0.05)), "flange edge is square")
        bore = (9 - 7 / 13) / 2
        self.assertFalse(contains(tris, (bore - 0.15, 0, 7)))
        self.assertTrue(contains(tris, (bore + 0.15, 0, 7)))

    def test_out_of_range_values_are_refused(self):
        cases = [
            ({"Screw_Protrusion": 14}, "reach the peg tip"),
            ({"Screw_Protrusion": 5}, "Screw_Protrusion"),
            ({"Screw_Diameter": 5}, "core wall"),
            ({"Collar_Flare": 2}, "Collar wall"),
            ({"Part": '"socket"', "Bushing_Diameter": 11}, "wall"),
        ]
        for params, message in cases:
            with self.subTest(**params), self.assertRaisesRegex(RuntimeError, f"Assertion.*{message}"):
                render(**params)


if __name__ == "__main__":
    unittest.main()
