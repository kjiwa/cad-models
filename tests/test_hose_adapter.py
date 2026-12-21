"""Property tests for hose_adapter: plug ends, tapered socket ends, stop rings and an open airway."""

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

MODEL_DIR = os.path.join(REPO_ROOT, "models", "hose_adapter")
ADAPTER_SCAD = os.path.join(MODEL_DIR, "hose_adapter.scad")
FAST = {"$fn": "32"}
WALL = 2
END = 20
XJP03_HEIGHT = 52
XJP03_PORT_BORE = 25.7
XCV11_CUFF_BORE = 37.5

_cache = {}


def render(**params):
    key = tuple(sorted(params.items()))
    if key not in _cache:
        _cache[key] = render_triangles(ADAPTER_SCAD, {**FAST, **{k: str(v) for k, v in params.items()}})
    return _cache[key]


def xjp03_params():
    with open(os.path.join(MODEL_DIR, "hose_adapter.json")) as f:
        preset = json.load(f)["parameterSets"]["Makita_XJP03"]
    return {k: f'"{v}"' if k.endswith("_Fit") else v for k, v in preset.items()}


def tool_radius(depth_from_face):
    return (30.65 + (31.5 - 30.65) / 21 * (END - depth_from_face)) / 2


def cuff_radius(depth_from_face):
    return (44.2 + (45.3 - 44.2) / 41 * (END - depth_from_face)) / 2


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class HoseAdapterTestCase(unittest.TestCase):
    def assertWall(self, tris, z, bore_radius, outer_radius):
        self.assertFalse(contains(tris, (bore_radius - 0.3, 0, z)), f"bore is too small at z={z}")
        self.assertTrue(contains(tris, (bore_radius + 0.3, 0, z)), f"bore is too large at z={z}")
        self.assertTrue(contains(tris, (outer_radius - 0.3, 0, z)), f"outside is too small at z={z}")
        self.assertFalse(contains(tris, (outer_radius + 0.3, 0, z)), f"outside is too large at z={z}")

    def test_default_plugs_fit_inside_both_ports(self):
        tris = render()
        for got, want in zip(fingerprint(tris)["bbox_size_mm"], (37, 37, 50)):
            self.assertAlmostEqual(got, want, delta=0.05)
        self.assertWall(tris, 5, 34.5 / 2 - WALL, 34.5 / 2)
        self.assertWall(tris, 45, 37 / 2 - WALL, 37 / 2)

    def test_tapered_plug_narrows_toward_its_tip(self):
        tris = render(Tool_Port_Base_Diameter=32.5)
        self.assertWall(tris, 1, (34.5 - 2 * 19 / 20) / 2 - WALL, (34.5 - 2 * 19 / 20) / 2)
        self.assertWall(tris, 19, (34.5 - 2 * 1 / 20) / 2 - WALL, (34.5 - 2 * 1 / 20) / 2)

    def test_xjp03_sockets_follow_the_port_and_cuff_tapers(self):
        tris = render(**xjp03_params())
        self.assertAlmostEqual(fingerprint(tris)["bbox_size_mm"][2], XJP03_HEIGHT, delta=0.05)
        for depth in (1, END - 1):
            self.assertWall(tris, depth, tool_radius(depth), tool_radius(depth) + WALL)
            self.assertWall(tris, XJP03_HEIGHT - depth, cuff_radius(depth), cuff_radius(depth) + WALL)

    def test_xjp03_stop_rings_catch_both_ports(self):
        tris = render(**xjp03_params())
        z = END + 0.9 * WALL
        self.assertTrue(contains(tris, (tool_radius(END) - 0.3, 0, z)), "no stop behind the tool port")
        self.assertTrue(contains(tris, (cuff_radius(END) - 0.3, 0, XJP03_HEIGHT - z)), "no stop behind the cuff")

    def test_xjp03_airway_is_no_narrower_than_the_port(self):
        tris = render(**xjp03_params())
        for z in range(1, XJP03_HEIGHT):
            self.assertFalse(contains(tris, (XJP03_PORT_BORE / 2, 0, z)), f"lip in the airway at z={z}")
        self.assertFalse(contains(tris, (XCV11_CUFF_BORE / 2, 0, XJP03_HEIGHT - END - WALL)), "lip at the cuff")
        self.assertEqual(shell_count(tris), 1)

    def test_bore_overhang_past_45_degrees_is_refused(self):
        with self.assertRaisesRegex(RuntimeError, "printable without supports"):
            render(**{**xjp03_params(), "Taper_Length": 10})

    def test_socket_that_narrows_toward_its_mouth_is_refused(self):
        for port in ("Tool_Port", "Vacuum_Port"):
            with self.subTest(port), self.assertRaisesRegex(RuntimeError, "narrows toward its mouth"):
                render(**{**xjp03_params(), f"{port}_Base_Diameter": 30})

    def test_port_taper_past_45_degrees_is_refused(self):
        for port in ("Tool_Port", "Vacuum_Port"):
            with self.subTest(port), self.assertRaisesRegex(RuntimeError, "taper is too steep"):
                render(**{f"{port}_Base_Diameter": 60, f"{port}_Base_Distance": 5})

    def test_every_preset_sets_the_same_parameters(self):
        with open(os.path.join(MODEL_DIR, "hose_adapter.json")) as f:
            presets = json.load(f)["parameterSets"]
        for name, values in presets.items():
            self.assertEqual(set(values), set(presets["Makita_XJP03"]), name)


if __name__ == "__main__":
    unittest.main()
