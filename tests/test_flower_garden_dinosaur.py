"""Property tests for flower_garden_dinosaur: one flat piece per species, scaling, lands, socket roof and eyes."""

import os
import shutil
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
sys.path.insert(0, os.path.dirname(__file__))

from geometry_fingerprint import render_triangles  # noqa: E402
from mesh_probe import contains, shell_count  # noqa: E402

SCAD = os.path.join(REPO_ROOT, "models", "flower_garden_dinosaur", "flower_garden_dinosaur.scad")

# Socket mouth centers and eye center in (x, y) at Length 100, from the peg axis at the ground line.
SPECIES = {
    "stegosaurus": {"sockets": [(-5, 48), (25, 48)], "eye": (49, 23)},
    "tyrannosaurus": {"sockets": [(-5, 57)], "eye": (34, 75)},
    "triceratops": {"sockets": [(-5, 50)], "eye": (39, 42)},
    "sauropod": {"sockets": [(-10, 52), (20, 52)], "eye": (41, 83)},
}

THICKNESS = 14
AXIS_Z = THICKNESS / 2
SOCKET_DEPTH = 14
MOUTH = 9
MIN_LENGTH = 82

_cache = {}


def render(species, **params):
    key = (species, tuple(sorted(params.items())))
    if key not in _cache:
        defines = {"$fn": "32", "Species": f'"{species}"', **{k: str(v) for k, v in params.items()}}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def scaled(point, length):
    return tuple(c * length / 100 for c in point)


def bore_radius(depth):
    return (MOUTH - depth / 13) / 2


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenDinosaurTestCase(unittest.TestCase):
    def test_each_species_is_one_flat_piece_on_the_bed(self):
        for species in SPECIES:
            with self.subTest(species=species):
                tris = render(species)
                zs = [p[2] for t in tris for p in t]
                self.assertEqual(shell_count(tris), 1)
                self.assertAlmostEqual(min(zs), 0, places=3)
                self.assertAlmostEqual(max(zs), THICKNESS, delta=0.01)

    def test_length_sets_the_x_extent(self):
        for species in SPECIES:
            for length in (100, 130):
                with self.subTest(species=species, length=length):
                    xs = [p[0] for t in render(species, Length=length) for p in t]
                    self.assertAlmostEqual(max(xs) - min(xs), length, delta=0.1)

    def test_pegged_foot_land_is_solid_and_flat(self):
        for species in SPECIES:
            for length in (100, 130):
                tris = render(species, Length=length)
                for x in (-6.4, 6.4):
                    with self.subTest(species=species, length=length, x=x):
                        self.assertTrue(contains(tris, (x, 0.4, AXIS_Z)), "foot land is missing")
                        self.assertFalse(contains(tris, (x, -0.4, AXIS_Z)), "foot reaches below the ground line")

    def assertLand(self, tris, x, y):
        for depth in (0.5, SOCKET_DEPTH - 0.5):
            for side in (-6.4, 6.4):
                self.assertTrue(contains(tris, (x + side, y - depth, AXIS_Z)), f"wall is thin at depth {depth}")
        self.assertTrue(contains(tris, (x, y - SOCKET_DEPTH - 1.9, AXIS_Z)), "floor is thin")
        for side in (-5.2, 5.2):
            self.assertFalse(contains(tris, (x + side, y + 0.3, AXIS_Z)), "land is not flat around the mouth")

    def test_socket_lands_carry_the_wall(self):
        for species, data in SPECIES.items():
            for length in (100, 130):
                tris = render(species, Length=length)
                for i, mouth in enumerate(data["sockets"]):
                    with self.subTest(species=species, length=length, socket=i):
                        self.assertLand(tris, *scaled(mouth, length))

    def test_socket_roof_is_a_flat_bridge_at_the_bore_radius(self):
        for species, data in SPECIES.items():
            tris = render(species)
            for i, (x, y) in enumerate(data["sockets"]):
                for depth in (1.0, SOCKET_DEPTH - 0.5):
                    for side in (-1.5, 0, 1.5):
                        roof = AXIS_Z + bore_radius(depth)
                        with self.subTest(species=species, socket=i, depth=depth, side=side):
                            self.assertFalse(contains(tris, (x + side, y - depth, roof - 0.15)), "roof sags into the bore")
                            self.assertTrue(contains(tris, (x + side, y - depth, roof + 0.15)), "roof is missing")

    def test_eye_is_recessed_in_both_faces(self):
        for species, data in SPECIES.items():
            for length in (100, 130):
                x, y = scaled(data["eye"], length)
                tris = render(species, Length=length)
                with self.subTest(species=species, length=length):
                    for z in (0.3, THICKNESS - 0.3):
                        self.assertFalse(contains(tris, (x, y, z)), f"no recess at z {z}")
                    self.assertTrue(contains(tris, (x, y, AXIS_Z)), "eye goes through")

    def test_peg_root_is_joined_to_the_foot_above_the_axis(self):
        for species in SPECIES:
            tris = render(species)
            for z in (4.5, 6.0):
                with self.subTest(species=species, z=z):
                    self.assertTrue(contains(tris, (0, -0.03, z)), "slot between the peg root and the foot")

    def test_shortest_length_renders_as_one_piece(self):
        for species in SPECIES:
            with self.subTest(species=species):
                self.assertEqual(shell_count(render(species, Length=MIN_LENGTH)), 1)

    def test_length_under_the_floor_is_refused(self):
        for species in SPECIES:
            with self.subTest(species=species), self.assertRaisesRegex(RuntimeError, "Assertion.*Length"):
                render(species, Length=40)


if __name__ == "__main__":
    unittest.main()
