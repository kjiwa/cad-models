"""Every flower_garden part has the set's peg and socket: a four-rib taper and its matching cone."""

import glob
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
from mesh_probe import contains  # noqa: E402
from test_flower_garden_dinosaur import AXIS_Z, SPECIES  # noqa: E402

SHOULDER, TIP, PEG_LENGTH, MOUTH = 9, 8, 13, 9
SOCKET_DEPTH = PEG_LENGTH + 1
TOL = 0.15
FIT_STEP = 0.2
OFFSETS = [(i - 2) * FIT_STEP for i in range(5)]
S = math.sqrt(0.5)

# Lying gauge pegs rest on their two lower rib crests, so the axis drops toward the tip.
TILT = math.atan((SHOULDER - TIP) / 2 / PEG_LENGTH * S)
LYING_AXIS = (0, math.cos(TILT), -math.sin(TILT))
LYING_UP = (0, math.sin(TILT), math.cos(TILT))


def _lying_ribs():
    return [tuple(a * S * (1, 0, 0)[i] + b * S * LYING_UP[i] for i in range(3)) for a in (1, -1) for b in (1, -1)]


SQUARE_RIBS = [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)]


def _lying_probes(axis):
    """Sideways, the bed normal and down, for a socket whose axis is parallel to the bed."""
    side = (axis[1], -axis[0], 0)
    return [side, (0, 0, 1), tuple(-c for c in side), (0, 0, -1)]


def _peg(origin, axis, ribs, length=PEG_LENGTH, fit=0):
    return {"origin": origin, "axis": axis, "ribs": ribs, "length": length, "fit": fit}


def _socket(origin, axis, fit=0, probes=SQUARE_RIBS):
    return {"origin": origin, "axis": axis, "fit": fit, "probes": probes}


def _gauge_pegs():
    pegs = [
        _peg(((i - 2) * 14, -0.15, (SHOULDER + fit) / 2 * S), LYING_AXIS, _lying_ribs(), fit=fit)
        for i, fit in enumerate(OFFSETS)
    ]
    return pegs + [_peg(((i - 2) * 14, -23, 15), (0, 0, 1), SQUARE_RIBS, fit=fit) for i, fit in enumerate(OFFSETS)]


def _lying_socket(origin, axis, fit=0):
    return _socket(origin, axis, fit, probes=_lying_probes(axis))


def _root_peg():
    """A lying peg on a face at y = 0 with its tip toward -Y."""
    axis = (0, -LYING_AXIS[1], LYING_AXIS[2])
    up = (0, -LYING_UP[1], LYING_UP[2])
    ribs = [tuple(a * S * (1, 0, 0)[i] + b * S * up[i] for i in range(3)) for a in (1, -1) for b in (1, -1)]
    return _peg((0, 0.15, SHOULDER / 2 * S), axis, ribs)


def _dinosaur(species, length=None):
    """A peg on the ground line, and sockets bored down from the back."""
    scale = (length or 100) / 100
    sockets = [_lying_socket((x * scale, y * scale, AXIS_Z), (0, -1, 0)) for x, y in SPECIES[species]["sockets"]]
    params = {"Species": f'"{species}"', **({"Length": str(length)} if length else {})}
    return ("flower_garden_dinosaur", params, [_root_peg()], sockets)


def _connector(params, angles):
    """A peg on the near end, and a socket in each leg fanned from the middle of the stem at the default length."""
    half = 30
    sockets = []
    for angle in angles:
        s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
        sockets.append(_lying_socket((half * s, half + half * c, AXIS_Z), (-s, -c, 0)))
    return ("flower_garden_connector", params, [_root_peg()], sockets)


def _stackable(params, holes=()):
    """A peg on top of the column, a socket in the middle of the head, and any others around it."""
    sockets = [_socket((x, y, 0), (0, 0, 1)) for x, y in [(0, 0), *holes]]
    return ("flower_garden_stackable", params, [_peg((0, 0, 25), (0, 0, 1), SQUARE_RIBS)], sockets)


def _base():
    """Through holes on the base pitch."""
    holes = [(30 * i, 30 * j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    return ("flower_garden_base", {}, [], [_socket((x, y, 0), (0, 0, 1)) for x, y in holes])


# (model, parameters, pegs, sockets); add a row for each new flower_garden part.
PARTS = [
    _base(),
    (
        "flower_garden_fit_gauge",
        {},
        _gauge_pegs(),
        [_socket(((i - 2) * 14, 28, SOCKET_DEPTH), (0, 0, -1), fit) for i, fit in enumerate(OFFSETS)]
        + [_lying_socket(((i - 2) * 14, 40, 7), (0, 1, 0), fit) for i, fit in enumerate(OFFSETS)],
    ),
    ("flower_garden_insert", {}, [_peg((0, 0, 9.6), (0, 0, 1), SQUARE_RIBS)], []),
    (
        "flower_garden_insert",
        {"Screw_Diameter": "3", "Screw_Protrusion": "14", "Insert_Diameter": "4"},
        [_peg((0, 0, 9.6), (0, 0, 1), SQUARE_RIBS)],
        [],
    ),
    (
        "flower_garden_insert",
        {"Screw_Diameter": "3", "Screw_Protrusion": "12", "Insert_Diameter": "4", "Collar_Depth": "14"},
        [_peg((0, 0, 15.6), (0, 0, 1), SQUARE_RIBS)],
        [],
    ),
    ("flower_garden_insert", {"Part": '"socket"'}, [], [_socket((0, 0, 0), (0, 0, 1))]),
    *[_dinosaur(species) for species in SPECIES],
    _dinosaur("stegosaurus", 130),
    _connector({}, [0]),
    _connector({"Part": '"elbow"'}, [30]),
    _connector({"Part": '"splitter"'}, [30, -30]),
    _connector({"Part": '"splitter"', "Branch_Count": "3"}, [60, 0, -60]),
    _stackable({}),
    _stackable({"Style": '"leaf"'}),
    _stackable({"Style": '"platform"'}, [(30 * math.cos(math.radians(a)), 30 * math.sin(math.radians(a))) for a in range(0, 360, 60)]),
]


# Parts a child handles. The gauge is an adult's tool and an insert is fastened to another part.
CHILD_MODELS = ("flower_garden_base", "flower_garden_connector", "flower_garden_dinosaur", "flower_garden_stackable")
# Longest line inside the small parts test cylinder of 16 CFR 1501.4, 2.25 in long by 1.25 in wide
CYLINDER_DIAGONAL = math.hypot(2.25, 1.25) * 25.4

_cache = {}


def render(model, params):
    key = (model, tuple(sorted(params.items())))
    if key not in _cache:
        scad = os.path.join(REPO_ROOT, "models", model, f"{model}.scad")
        _cache[key] = render_triangles(scad, {"$fn": "32", **params}, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def variants(model):
    """The default and every preset, as (name, defines)."""
    path = os.path.join(REPO_ROOT, "models", model, f"{model}.json")
    presets = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            presets = json.load(f)["parameterSets"]
    quoted = lambda v: v if v.replace(".", "", 1).lstrip("-").isdigit() else f'"{v}"'  # noqa: E731
    return [("default", {})] + [(name, {k: quoted(v) for k, v in params.items()}) for name, params in presets.items()]


def span(tris):
    """Longest extent along Z or along a direction in the bed plane: a lower bound on the part's longest dimension."""
    points = {p for t in tris for p in t}
    directions = [(0, 0, 1)] + [(math.cos(math.radians(d)), math.sin(math.radians(d)), 0) for d in range(0, 180, 15)]
    extents = ([sum(a * b for a, b in zip(p, d)) for p in points] for d in directions)
    return max(max(e) - min(e) for e in extents)


def point(origin, axis, along, direction, radius):
    return tuple(origin[i] + along * axis[i] + radius * direction[i] for i in range(3))


def between(a, b):
    """Unit vector halfway between two perpendicular unit vectors."""
    return tuple((a[i] + b[i]) * S for i in range(3))


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class FlowerGardenInterfaceTestCase(unittest.TestCase):
    def assertPeg(self, tris, peg):
        for along in (1.0, peg["length"] - 1.0):
            radius = (SHOULDER + peg["fit"] - (SHOULDER - TIP) * along / PEG_LENGTH) / 2
            for rib in peg["ribs"]:
                at = lambda r: point(peg["origin"], peg["axis"], along, rib, r)  # noqa: E731
                self.assertTrue(contains(tris, at(radius - TOL)), f"rib {rib} is short at {along}")
                self.assertFalse(contains(tris, at(radius + TOL)), f"rib {rib} is proud at {along}")
            gap = between(*self._adjacent(peg["ribs"]))
            self.assertFalse(contains(tris, point(peg["origin"], peg["axis"], along, gap, radius - 0.5)), f"no rib gap at {along}")

    @staticmethod
    def _adjacent(ribs):
        first = ribs[0]
        second = next(r for r in ribs[1:] if abs(sum(a * b for a, b in zip(first, r))) < 1e-6)
        return first, second

    def assertSocket(self, tris, socket):
        for along in (1.0, SOCKET_DEPTH - 0.5):
            radius = (MOUTH + socket["fit"] - (SHOULDER - TIP) * along / PEG_LENGTH) / 2
            for direction in socket["probes"]:
                at = lambda r: point(socket["origin"], socket["axis"], along, direction, r)  # noqa: E731
                self.assertFalse(contains(tris, at(radius - TOL)), f"bore is tight at {along}")
                self.assertTrue(contains(tris, at(radius + TOL)), f"bore is loose at {along}")

    def test_every_part_has_a_row(self):
        models = {os.path.basename(p) for p in glob.glob(os.path.join(REPO_ROOT, "models", "flower_garden_*"))}
        self.assertTrue(models, "no flower_garden models")
        self.assertEqual(models, {model for model, *_ in PARTS})

    def test_child_parts_exceed_the_small_parts_cylinder(self):
        for model in CHILD_MODELS:
            for name, params in variants(model):
                with self.subTest(model=model, variant=name):
                    self.assertGreater(span(render(model, params)), CYLINDER_DIAGONAL)

    def test_pegs_and_sockets_match_the_interface(self):
        for model, params, pegs, sockets in PARTS:
            tris = render(model, params)
            for i, peg in enumerate(pegs):
                with self.subTest(model=model, params=params, peg=i):
                    self.assertPeg(tris, peg)
            for i, socket in enumerate(sockets):
                with self.subTest(model=model, params=params, socket=i):
                    self.assertSocket(tris, socket)


if __name__ == "__main__":
    unittest.main()
