"""Property tests for flower_garden_insert: screw-held peg, collar, socket plug with its insert, socket bushing, presets and limits."""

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
THROUGH = {"Screw_Diameter": 3, "Screw_Head_Height": 3}
THROUGH_LENGTH = PEG_LENGTH - 3
CLEARANCE_RADIUS = (3 + 0.2) / 2
LAYER = 0.2
INSERT_LENGTH = 5.7
POCKET_RADIUS = 4 / 2
POCKET_WALL = 1.55
PLUG = {"Part": '"plug"', "Screw_Diameter": 3}
PLUG_WIDE, PLUG_NARROW, PLUG_LENGTH = 7.95, 7.4, 9
PLUG_COLLAR, PLUG_BORE, PLUG_FLARE, PLUG_DIAMETER = 14, 9.5, 1.5, 14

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


def plug_radius(z, fit=0):
    return (PLUG_WIDE + fit + (PLUG_NARROW - PLUG_WIDE) * z / PLUG_LENGTH) / 2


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

    def test_through_peg_is_open_from_the_seat_to_the_tip(self):
        tris = render(**THROUGH)
        height = COLLAR + DISC + THROUGH_LENGTH
        self.assertEqual(shell_count(tris), 1)
        self.assertAlmostEqual(size(tris)[2], height, delta=0.01)
        for z in (COLLAR + 0.1, COLLAR + 0.3, COLLAR + 0.5, COLLAR + DISC + 0.1, height - 0.05):
            with self.subTest(z=z):
                self.assertFalse(contains(tris, (0, 0, z)), "screw hole is blocked")
        for z in (COLLAR + 0.5, height - 0.6):
            with self.subTest(z=z):
                self.assertFalse(contains(tris, (CLEARANCE_RADIUS - 0.1, 0, z)), "clearance hole is tight")
                self.assertTrue(contains(tris, (CLEARANCE_RADIUS + 0.1, 0, z)), "clearance hole is wide")

    def test_through_peg_seat_steps_from_a_slot_to_a_square(self):
        tris = render(**THROUGH)
        slot, square = COLLAR + LAYER / 2, COLLAR + 1.5 * LAYER
        inside, outside = CLEARANCE_RADIUS - 0.1, CLEARANCE_RADIUS + 0.1
        self.assertFalse(contains(tris, (BORE / 2 - 0.5, 0, slot)), "slot does not cross the bore")
        self.assertTrue(contains(tris, (0, outside, slot)), "slot is wide")
        self.assertFalse(contains(tris, (inside, inside, square)), "square is missing its corners")
        self.assertTrue(contains(tris, (outside, 0, square)), "second layer is still a slot")
        self.assertTrue(contains(tris, (inside, inside, COLLAR + 2.5 * LAYER)), "hole above the steps is not round")

    def test_through_wood_peg_is_open_at_both_ends(self):
        tris = render(Collar_Depth=0, **THROUGH)
        self.assertEqual(shell_count(tris), 1)
        for z in (0.05, DISC + THROUGH_LENGTH - 0.05):
            self.assertFalse(contains(tris, (0, 0, z)), "screw hole is blocked")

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

    def test_plug_is_a_cone_with_its_wide_end_on_the_bed(self):
        for name, tris in (("parameters", render(**PLUG)), ("preset", preset("Stem_Plug"))):
            with self.subTest(source=name):
                self.assertEqual(shell_count(tris), 1)
                self.assertAlmostEqual(size(tris)[2], PLUG_LENGTH, delta=0.01)
                for z in (2, PLUG_LENGTH - 2):
                    self.assertTrue(contains(tris, (plug_radius(z) - 0.1, 0, z)), "plug is narrow")
                    self.assertFalse(contains(tris, (plug_radius(z) + 0.1, 0, z)), "plug is wide")
                self.assertFalse(contains(tris, (plug_radius(0) - 0.1, 0, 0.05)), "bed edge is square")
                self.assertTrue(contains(tris, (plug_radius(0) - 1, 0, 0.05)), "face under the screw head is missing")

    def test_plug_insert_pocket_opens_on_the_wide_face(self):
        for name, tris in (("parameters", render(**PLUG)), ("preset", preset("Stem_Plug"))):
            with self.subTest(source=name):
                for z in (0.6, INSERT_LENGTH - 0.2):
                    self.assertFalse(contains(tris, (POCKET_RADIUS - 0.1, 0, z)), "insert pocket is tight")
                    self.assertTrue(contains(tris, (POCKET_RADIUS + 0.1, 0, z)), "insert pocket is wide")
                    self.assertTrue(contains(tris, (POCKET_RADIUS + POCKET_WALL, 0, z)), "pocket wall is thin")
                self.assertFalse(contains(tris, (0, 0, 0.05)), "insert pocket is closed at the wide face")
                for z in (INSERT_LENGTH + 0.2, PLUG_LENGTH - 0.05):
                    self.assertFalse(contains(tris, (CLEARANCE_RADIUS - 0.1, 0, z)), "screw hole is tight")
                    self.assertTrue(contains(tris, (CLEARANCE_RADIUS + 0.1, 0, z)), "screw hole is wide")

    def test_plug_fit_moves_both_diameters(self):
        for fit in (-0.2, 0.2):
            tris = render(Plug_Fit=fit, **PLUG)
            for z in (2, PLUG_LENGTH - 2):
                with self.subTest(fit=fit, z=z):
                    self.assertTrue(contains(tris, (plug_radius(z, fit) - 0.05, 0, z)), "plug is narrow")
                    self.assertFalse(contains(tris, (plug_radius(z, fit) + 0.05, 0, z)), "plug is wide")

    def test_plug_peg_has_a_collar_that_reaches_past_the_plug(self):
        tris = preset("Plug_Peg")
        self.assertEqual(shell_count(tris), 1)
        self.assertAlmostEqual(size(tris)[2], PLUG_COLLAR + DISC + THROUGH_LENGTH, delta=0.01)
        self.assertAlmostEqual(size(tris)[0], PLUG_DIAMETER, delta=0.1)
        self.assertGreaterEqual(PLUG_COLLAR, PLUG_LENGTH)
        for z in (0.7, PLUG_COLLAR - 0.3):
            radius = (PLUG_BORE + PLUG_FLARE * (PLUG_COLLAR - z) / PLUG_COLLAR) / 2
            self.assertFalse(contains(tris, (radius - 0.1, 0, z)), "collar bore is tight")
            self.assertTrue(contains(tris, (radius + 0.1, 0, z)), "collar bore is loose")
        self.assertTrue(contains(tris, (3, 0, PLUG_COLLAR + 0.5)), "stem seat is missing")
        self.assertFalse(contains(tris, (0, 0, PLUG_COLLAR + DISC + THROUGH_LENGTH - 0.05)), "peg tip is closed")

    def test_out_of_range_values_are_refused(self):
        cases = [
            ({"Screw_Protrusion": 14}, "reach the peg tip"),
            ({"Screw_Protrusion": 5}, "Screw_Protrusion"),
            ({"Screw_Diameter": 5}, "core wall"),
            ({"Collar_Flare": 2}, "Collar wall"),
            ({"Part": '"socket"', "Bushing_Diameter": 11}, "wall"),
            ({**THROUGH, "Screw_Head_Height": 7}, "Screw_Head_Height"),
            ({**THROUGH, "Screw_Diameter": 4.5}, "core wall"),
            ({**PLUG, "Insert_Diameter": 4.6}, "wall around the insert"),
            ({**PLUG, "Plug_Fit": -0.5}, "raise Plug_Fit"),
            ({**PLUG, "Insert_Diameter": 3.6}, "ledge around the screw clearance hole"),
            ({**PLUG, "Insert_Length": 0}, "Insert_Length"),
            ({**PLUG, "Plug_Length": 6.5}, "ledge under the insert"),
            ({**PLUG, "Plug_Narrow_Diameter": 8}, "under Plug_Wide_Diameter"),
            ({**PLUG, "Plug_Narrow_Diameter": 5}, "wall around the screw hole"),
            ({**PLUG, "Plug_Wide_Diameter": 9}, "socket mouth"),
            ({**PLUG, "Plug_Fit": 1.1}, "socket mouth"),
            ({**PLUG, "Plug_Length": 1}, "Plug_Length"),
        ]
        for params, message in cases:
            with self.subTest(**params), self.assertRaisesRegex(RuntimeError, f"Assertion.*{message}"):
                render(**params)


if __name__ == "__main__":
    unittest.main()
