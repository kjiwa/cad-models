"""Property tests for router_flush_trim_base: the layout jig's marks and lips, and the plate's relief, holes and seats."""

import os
import shutil
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
sys.path.insert(0, os.path.dirname(__file__))

from geometry_fingerprint import fingerprint, render_triangles  # noqa: E402
from mesh_probe import contains  # noqa: E402

BASE_SCAD = os.path.join(REPO_ROOT, "models", "router_flush_trim_base", "router_flush_trim_base.scad")
WIDTH = 152.4
LENGTH = 381.0
THICKNESS = 12.0
FRONT = -76.2
SIDE = WIDTH / 2
RELIEF = 3.0
SHOULDER = 20.0
BIT_RADIUS = 34.925 / 2
OFFSET = 46.669
SCREWS = ((OFFSET, OFFSET), (-OFFSET, OFFSET), (-OFFSET, -OFFSET), (OFFSET, -OFFSET))
HOLE_RADIUS = 5.556 / 2
COUNTERBORE_RADIUS = 11.1125 / 2
SEAT_FLOOR = THICKNESS - 5.0
HANDLE = 250.0
HANDLE_RADIUS = 6.5 / 2
JIG_THICKNESS = 5.0
LIP_HEIGHT = 8.0
LIP_WIDTH = 6.0
MARK_RADIUS = 3.4 / 2
JIG_MARGIN = 12.0
SLOT_X = 51.7
MID_JIG = JIG_THICKNESS / 2
MID_LIP = JIG_THICKNESS + LIP_HEIGHT / 2
PLATE = {"Part": '"plate"'}
FAST = {"$fn": "32"}

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        _cache[key] = render_triangles(
            BASE_SCAD, {**FAST, **{k: str(v) for k, v in params.items()}}, openscadpath=os.path.join(REPO_ROOT, "lib")
        )
    return _cache[key]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class JigTestCase(unittest.TestCase):
    def test_bounding_box_covers_the_plate_front_to_past_the_rear_screws(self):
        size = fingerprint(render())["bbox_size_mm"]
        want = (WIDTH + LIP_WIDTH, -FRONT + LIP_WIDTH + OFFSET + JIG_MARGIN, JIG_THICKNESS + LIP_HEIGHT)
        for got, expected in zip(size, want):
            self.assertAlmostEqual(got, expected, delta=0.05)

    def test_marking_holes_sit_on_the_screws_and_the_bit_axis(self):
        tris = render()
        for x, y in (*SCREWS, (0, 0)):
            self.assertFalse(contains(tris, (x, y, MID_JIG)), f"no marking hole at ({x}, {y})")
            self.assertTrue(contains(tris, (x + MARK_RADIUS + 1, y, MID_JIG)), f"marking hole at ({x}, {y}) is too wide")

    def test_lips_register_on_the_front_end_and_one_side(self):
        tris = render()
        self.assertTrue(contains(tris, (0, FRONT - 0.2, MID_LIP)), "front lip does not reach the front end")
        self.assertFalse(contains(tris, (0, FRONT + 0.2, MID_LIP)), "front lip overlaps the plate")
        self.assertTrue(contains(tris, (-SIDE - 0.2, 0, MID_LIP)), "side lip does not reach the side")
        self.assertFalse(contains(tris, (-SIDE + 0.2, 0, MID_LIP)), "side lip overlaps the plate")
        self.assertFalse(contains(tris, (SIDE - 0.2, 0, MID_LIP)), "second side has a lip")
        self.assertFalse(contains(tris, (SIDE + 0.2, 0, MID_JIG)), "jig overhangs the second side")

    def test_pencil_slots_lie_on_the_shoulder_line(self):
        tris = render()
        for x in (SLOT_X, -SLOT_X):
            self.assertFalse(contains(tris, (x, SHOULDER, MID_JIG)), f"no pencil slot at x={x}")
            self.assertTrue(contains(tris, (x, SHOULDER + 2, MID_JIG)), f"pencil slot at x={x} is too wide")
        self.assertTrue(contains(tris, (0, SHOULDER, MID_JIG)), "slots join across the jig")


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class PlateTestCase(unittest.TestCase):
    def test_bounding_box_is_width_by_length_by_thickness(self):
        size = fingerprint(render(**PLATE))["bbox_size_mm"]
        for got, want in zip(size, (WIDTH, LENGTH, THICKNESS)):
            self.assertAlmostEqual(got, want, delta=0.05)

    def test_relief_runs_from_the_front_end_to_the_shoulder(self):
        tris = render(**PLATE)
        self.assertFalse(contains(tris, (60, -30, RELIEF - 0.3)), "relief is too shallow")
        self.assertTrue(contains(tris, (60, -30, RELIEF + 0.3)), "relief is too deep")
        self.assertFalse(contains(tris, (60, SHOULDER - 0.5, RELIEF / 2)), "relief stops short of the shoulder")
        self.assertTrue(contains(tris, (60, SHOULDER + 0.5, RELIEF / 2)), "relief runs past the shoulder")

    def test_bit_hole_matches_its_diameter(self):
        tris = render(**PLATE)
        self.assertFalse(contains(tris, (BIT_RADIUS - 0.3, 0, THICKNESS / 2)), "bit hole is too small")
        self.assertTrue(contains(tris, (BIT_RADIUS + 0.3, 0, THICKNESS / 2)), "bit hole is too large")

    def test_screw_axes_are_empty_through_the_plate(self):
        tris = render(**PLATE)
        for x, y in SCREWS:
            for z in (RELIEF + 0.3, THICKNESS / 2, THICKNESS - 0.3):
                self.assertFalse(contains(tris, (x, y, z)), f"hole at ({x}, {y}) is blocked at z={z}")
            self.assertTrue(contains(tris, (x + HOLE_RADIUS + 0.3, y, THICKNESS - 0.3)), f"hole at ({x}, {y}) is too wide")

    def test_counterbores_leave_the_seat_under_the_top_face(self):
        tris = render(**PLATE)
        for x, y in SCREWS:
            inside = (x + COUNTERBORE_RADIUS - 0.3, y)
            self.assertFalse(contains(tris, (*inside, SEAT_FLOOR - 0.2)), f"counterbore at ({x}, {y}) is too shallow")
            self.assertTrue(contains(tris, (*inside, SEAT_FLOOR + 0.2)), f"counterbore at ({x}, {y}) is too deep")
            outside = (x + COUNTERBORE_RADIUS + 0.3, y, SEAT_FLOOR - 0.2)
            self.assertTrue(contains(tris, outside), f"counterbore at ({x}, {y}) is too wide")

    def test_handle_hole_is_countersunk_from_the_reference_face(self):
        tris = render(**PLATE)
        self.assertFalse(contains(tris, (0, HANDLE, THICKNESS / 2)), "no handle hole")
        self.assertTrue(contains(tris, (HANDLE_RADIUS + 0.3, HANDLE, THICKNESS - 1)), "handle hole is too wide")
        self.assertFalse(contains(tris, (HANDLE_RADIUS + 1.5, HANDLE, 0.3)), "no countersink at the reference face")
        self.assertTrue(contains(tris, (HANDLE_RADIUS + 1.5, HANDLE, THICKNESS / 2)), "countersink is too deep")

    def test_zero_handle_distance_leaves_the_tail_solid(self):
        tris = render(Handle_Distance=0, **PLATE)
        self.assertTrue(contains(tris, (0, HANDLE, THICKNESS / 2)))

    def test_jig_and_plate_follow_the_screw_parameters_together(self):
        cases = (({"Screw_Angle": 0}, (66, 0)), ({"Screw_Circle_Diameter": 120}, (42.426, 42.426)))
        for params, (x, y) in cases:
            with self.subTest(params=params):
                jig = render(**params)
                plate = render(**params, **PLATE)
                self.assertFalse(contains(jig, (x, y, MID_JIG)), "jig mark did not move")
                self.assertTrue(contains(jig, (OFFSET, OFFSET, MID_JIG)), "jig mark stayed at the default")
                self.assertFalse(contains(plate, (x, y, THICKNESS - 0.3)), "plate hole did not move")
                self.assertTrue(contains(plate, (OFFSET, OFFSET, THICKNESS - 0.3)), "plate hole stayed at the default")

    def test_layout_and_assembly_render(self):
        for part in ("layout", "assembly"):
            with self.subTest(part=part):
                self.assertTrue(render(Part=f'"{part}"'))

    def test_invalid_parameters_are_rejected(self):
        cases = (
            ({"Screw_Circle_Diameter": 200}, "inside the plate"),
            ({"Shoulder_Distance": 45}, "straddles the shoulder"),
            ({"Relief_Depth": 8}, "no counterbore in the relief"),
            ({"Shoulder_Distance": 400}, "Shoulder_Distance must lie on the plate"),
            ({"Handle_Distance": 302}, "Handle_Distance must lie"),
            ({"Handle_Distance": 15}, "Handle_Distance must lie"),
            ({"Handle_Distance": 60}, "behind the router base"),
            ({"Handle_Distance": 66, "Screw_Angle": 0}, "behind the router base"),
            (
                {"Plate_Width": 260, "Bit_Distance": 120, "Screw_Circle_Diameter": 200, "Screw_Angle": 0, "Handle_Distance": 100},
                "clear the screw counterbores",
            ),
            ({"Bit_Hole_Diameter": 45}, "Bit_Hole_Diameter must stay inside the relief"),
            ({"Part": '"fence"'}, "Part must be"),
        )
        for params, message in cases:
            with self.subTest(params=params):
                with self.assertRaises(RuntimeError) as ctx:
                    render(**params)
                self.assertIn(message, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
