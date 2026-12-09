"""Property tests for the shared board mount column rule (lib/pegboard/mount.scad).

Auto columns are the most holes whose Peglock base fits within the body, so the plate never shows
beyond it. An explicit Hole_Columns overrides the rule.
"""

import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

sys.path.insert(0, os.path.dirname(__file__))

from geometry_fingerprint import fingerprint, render_triangles  # noqa: E402
from mesh_probe import contains  # noqa: E402

LIB_PATH = os.path.join(REPO_ROOT, "lib")
FAST = {"$fn": "32"}

# Each config has a body width where the old rule floor(body / 22) made the plate wider than the body.
# (model, params, body width, old plate width)
OVERSHOOT_CASES = (
    ("wall_holder", {"Columns": "3"}, 44.45, 47.4),
    ("wall_hook", {"Arm_Width": "45"}, 45.0, 47.4),
    ("wall_magnet_mount", {"Columns": "3"}, 44.0, 47.4),
    ("wall_bit_holder", {"Columns": "7"}, 7 * (2 * 6.75 / 3**0.5 + 2 * 2.68), 98.2),
    ("wall_shotgun_shell_holder", {"Columns": "1", "Wall_Thickness": "11"}, 45.0, 47.4),
)

CLASS_CHECK = """
include <pegboard/mount.scad>
for (spacing = [25.4, 15.875])
  for (w = [22 : 0.25 : 400]) {
    n = board_hole_columns("peglock", 0, w, spacing, 5.7);
    assert(peglock_base_width(n, SOCKET_WIDTH, spacing) <= w, str("base for ", n, " columns exceeds width ", w, " at spacing ", spacing));
    assert(peglock_base_width(n + 1, SOCKET_WIDTH, spacing) > w, str("column ", n + 1, " also fits width ", w, " at spacing ", spacing));
  }
assert(board_hole_columns("peglock", 4, 100, 25.4, 5.7) == 4, "explicit request must win");
"""

MONOLITHIC_CHECK = """
include <pegboard/mount.scad>
pin_d = 5.7;
for (spacing = [25.4, 15.875])
  for (w = [10 : 0.25 : 400]) {
    old_plate = max(w, spacing);
    old_cols = max(floor((old_plate - pin_d) / spacing) + 1, 1);
    n = board_hole_columns("monolithic", 0, w, spacing, pin_d);
    assert(n == old_cols, str("monolithic auto columns ", n, " != ", old_cols, " at width ", w, " spacing ", spacing));
    assert(board_mount_size("monolithic", [w, 10], n, spacing, pin_d)[0] == old_plate, str("monolithic plate width changed at width ", w, " spacing ", spacing));
    for (req = [1 : 10])
      assert(board_mount_size("monolithic", [w, 10], req, spacing, pin_d)[0] >= (req - 1) * spacing + pin_d, str("plate misses ", req, " pegs at width ", w, " spacing ", spacing));
  }
"""

VALIDATION_CASES = (
    ("-1", "Hole_Columns must not be negative"),
    ("1.5", "Hole_Columns must be an integer"),
    ("11", "Hole_Columns must be at most 10"),
)
MOUNT_TYPES = ("peglock", "monolithic", "screws")


def model_scad(model):
    return os.path.join(REPO_ROOT, "models", model, f"{model}.scad")


def plate_width(model, params):
    tris = render_triangles(model_scad(model), {**FAST, **params}, openscadpath=LIB_PATH)
    return fingerprint(tris)["bbox_size_mm"][0]


def run_echo(source):
    """Evaluate source with echo export, which exits 0 on a failed assert; asserts surface as ERROR text."""
    with tempfile.TemporaryDirectory() as tmp:
        scad = os.path.join(tmp, "check.scad")
        with open(scad, "w", encoding="utf-8") as f:
            f.write(source)
        out = os.path.join(tmp, "check.echo")
        env = dict(os.environ, OPENSCADPATH=LIB_PATH)
        result = subprocess.run(["openscad", "-o", out, scad], env=env, capture_output=True, text=True)
        with open(out, encoding="utf-8") as f:
            return result.stdout + result.stderr + f.read()


def render_output(model, mount, hole_columns):
    """Render a model with Mount_Type and Hole_Columns set and return stderr, where a failed assert surfaces."""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, OPENSCADPATH=LIB_PATH)
        defines = [f'Mount_Type="{mount}"', f"Hole_Columns={hole_columns}", "$fn=8"]
        cmd = ["openscad", "-o", os.path.join(tmp, "out.stl")] + [a for d in defines for a in ("-D", d)] + [model_scad(model)]
        return subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120).stderr


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class BoardMountTestCase(unittest.TestCase):
    def test_auto_columns_fit_within_width(self):
        output = run_echo(CLASS_CHECK)
        self.assertNotIn("ERROR", output)

    def test_class_check_detects_a_violation(self):
        self.assertIn("ERROR: Assertion", run_echo(CLASS_CHECK.replace("<= w", "< 0")))

    def test_monolithic_keeps_its_own_fit_rule(self):
        self.assertNotIn("ERROR", run_echo(MONOLITHIC_CHECK))

    def test_hole_columns_validation(self):
        for model in ("wall_holder", "wall_hook", "wall_magnet_mount", "wall_bit_holder", "wall_shotgun_shell_holder"):
            for mount, (value, message) in itertools.product(MOUNT_TYPES, VALIDATION_CASES):
                with self.subTest(model=model, mount=mount, value=value):
                    output = render_output(model, mount, value)
                    self.assertRegex(output, rf"(?m)^ERROR: Assertion .*{re.escape(message)}")

    def test_plate_never_exceeds_body(self):
        for model, params, body, old_plate in OVERSHOOT_CASES:
            with self.subTest(model=model):
                self.assertAlmostEqual(plate_width(model, params), body, delta=0.05)

    def test_explicit_columns_override_auto(self):
        for model, params, body, old_plate in OVERSHOOT_CASES:
            if body >= 47.4:
                continue
            with self.subTest(model=model):
                self.assertAlmostEqual(plate_width(model, {**params, "Hole_Columns": "2"}), 47.4, delta=0.05)

    def test_explicit_columns_can_widen_plate_past_body(self):
        self.assertAlmostEqual(plate_width("wall_holder", {"Columns": "3", "Hole_Columns": "3"}), 72.8, delta=0.05)


# Plate y span in STL coordinates (the models are rotated 180 degrees about Z): 0 is the front face, where the countersinks open.
PLATE_T = 1.5875
SCREW_D = 4.7625
HEAD_D = 9.525
SCREW_MOUNT = {
    "Mount_Type": '"screws"',
    "Include_Screw_Countersink": "true",
    "Columns": "3",
    "Rows": "3",
    "Screw_Hole_Rows": "3",
    "Screw_Hole_Inset": "8",
}


EAR_INSET = (HEAD_D + 6) / 2


def screw_positions(width, height, rows, inset):
    def axis(extent, count, edge):
        if count == 1:
            return [0.0]
        half = extent / 2 - edge
        return [-half + i * 2 * half / (count - 1) for i in range(count)]

    return [(x, z) for x in axis(width, 2, EAR_INSET) for z in axis(height, rows, inset)]


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class ScrewMountTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = {**FAST, **SCREW_MOUNT}
        cls.tris = render_triangles(model_scad("wall_magnet_mount"), cls.params, openscadpath=LIB_PATH)
        size = fingerprint(cls.tris)["bbox_size_mm"]
        cls.positions = screw_positions(size[0], size[2], 3, 8)

    def test_holes_at_grid_positions(self):
        self.assertEqual(len(self.positions), 6)
        for x, z in self.positions:
            with self.subTest(x=x, z=z):
                self.assertFalse(contains(self.tris, (x, PLATE_T / 2, z)), "no hole through the plate")
                self.assertTrue(contains(self.tris, (x + SCREW_D, PLATE_T / 2, z)), "plate beside the hole is missing")

    def test_plate_is_solid_between_holes(self):
        self.assertTrue(contains(self.tris, (0, PLATE_T / 2, self.positions[0][1] / 2)))

    def test_countersink_opens_on_front_face(self):
        x, z = self.positions[0]
        r = (SCREW_D + HEAD_D) / 4
        self.assertFalse(contains(self.tris, (x + r, 0.05, z)), "front face is not countersunk")
        self.assertTrue(contains(self.tris, (x + r, PLATE_T - 0.05, z)), "back face is countersunk")

    def test_countersink_off_gives_straight_holes(self):
        tris = render_triangles(
            model_scad("wall_magnet_mount"), {**self.params, "Include_Screw_Countersink": "false"}, openscadpath=LIB_PATH
        )
        x, z = self.positions[0]
        r = (SCREW_D + HEAD_D) / 4
        self.assertFalse(contains(tris, (x, 0.05, z)), "hole is missing")
        self.assertTrue(contains(tris, (x + r, 0.05, z)), "front face is still countersunk")

    def test_heads_overhanging_the_plate_are_rejected(self):
        params = {**self.params, "Columns": "1", "Rows": "1", "Screw_Hole_Rows": "2", "Screw_Hole_Inset": "2"}
        with self.assertRaises(RuntimeError) as ctx:
            render_triangles(model_scad("wall_magnet_mount"), params, openscadpath=LIB_PATH)
        self.assertIn("reduce Screw_Hole_Inset or Screw_Head_Diameter", str(ctx.exception))

    def test_heads_overhanging_the_plate_sides_are_rejected(self):
        params = {"$fn": "32", "Mount_Type": '"screws"', "Screw_Placement": '"back"', "Screw_Hole_Columns": "2", "Screw_Hole_Inset": "2"}
        with self.assertRaises(RuntimeError) as ctx:
            render_triangles(model_scad("wall_holder"), params, openscadpath=LIB_PATH)
        self.assertIn("reduce Screw_Hole_Inset or Screw_Head_Diameter", str(ctx.exception))

    def test_single_row_is_centered(self):
        tris = render_triangles(model_scad("wall_magnet_mount"), {**self.params, "Screw_Hole_Rows": "1"}, openscadpath=LIB_PATH)
        x = self.positions[0][0]
        self.assertFalse(contains(tris, (x, PLATE_T / 2, 0)))
        self.assertTrue(contains(tris, (0, PLATE_T / 2, 0)))


if __name__ == "__main__":
    unittest.main()
