"""Property tests for equation_tile: the figure follows the equation, and the parts fit each other."""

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

SCAD = os.path.join(REPO_ROOT, "models", "equation_tile", "equation_tile.scad")
TILE, THICKNESS, DEPTH = 100, 4, 1.6
HALF = TILE / 2
MIN_FEATURE = 1.2
LINE_WIDTH = 1.2
SPAN = 20
# A scan line that crosses several stripes steeply and one at a time.
PROBE_Y = 31.3
MID_FIGURE = THICKNESS - DEPTH / 2
CONNECTOR_LENGTH, CONNECTOR_WIDTH, CONNECTOR_CLEARANCE = 16, 6, 0.15
POCKET_DEPTH = (THICKNESS - DEPTH) / 2
KEY_THICKNESS = POCKET_DEPTH - 0.2
LOBE_INSET = CONNECTOR_LENGTH / 2 - CONNECTOR_WIDTH / 2
EDGE_POSITIONS = (-25, 25)
EDGES = {"east": (1, 0), "north": (0, 1), "west": (-1, 0), "south": (0, -1)}
GAUGE_STEP = 0.05
GAUGE_STATIONS = (-15, 0, 15)
GAUGE_FRONT = 2
GAUGE_NOTCH = 1

_cache = {}


def render(**params):
    params = {"Style": "region", **params}
    key = tuple(sorted(params.items()))
    if key not in _cache:
        defines = {k: f'"{v}"' if isinstance(v, str) else str(v) for k, v in params.items()}
        _cache[key] = render_triangles(SCAD, defines, openscadpath=os.path.join(REPO_ROOT, "lib"))
    return _cache[key]


def signed_power(v, power):
    return math.copysign(abs(v) ** power, v)


def stripes(x, y, p):
    phase = math.radians(p.get("Phase", 0))
    return signed_power(y, p.get("Power", 1)) * math.sin(p.get("X_Frequency", 2) * x) - signed_power(
        x, p.get("Power", 1)
    ) * math.cos(p.get("Y_Frequency", 2) * y - phase)


def rings(x, y, p):
    return math.sin(x * x + y * y) - math.cos(x * y)


def chladni(x, y, p):
    m, n = p.get("X_Frequency", 2), p.get("Y_Frequency", 2)
    return math.cos(m * x) * math.cos(n * y) + math.cos(n * x) * math.cos(m * y)


EQUATIONS = {"stripes": stripes, "rings": rings, "chladni": chladni}


def field_at(params):
    """F over tile millimeters for the window and equation that `params` selects."""
    scale = params.get("Window_Span", SPAN) / TILE
    cx, cy = params.get("Window_Center_X", 0), params.get("Window_Center_Y", 0)
    f = EQUATIONS[params.get("Equation", "stripes")]
    return lambda x, y: f(cx + x * scale, cy + y * scale, params)


def clear_of_curve(f, x, y, radius=MIN_FEATURE):
    """Whether F keeps one sign on the whole disk around (x, y)."""
    inside = f(x, y) > 0
    return all(
        (f(x + r * math.cos(a), y + r * math.sin(a)) > 0) == inside
        for r in (radius / 2, radius)
        for a in (k * math.pi / 12 for k in range(24))
    )


def clear_points(f):
    steps = [-HALF + 1.7 + k * 3.1 for k in range(32)]
    return [(x, y) for x in steps for y in steps if clear_of_curve(f, x, y)]


def bisect(predicate, lo, hi):
    """Value in [lo, hi] at which the predicate stops matching its value at lo."""
    first = predicate(lo)
    for _ in range(30):
        mid = (lo + hi) / 2
        if predicate(mid) == first:
            lo = mid
        else:
            hi = mid
    return lo


def unit_normal(f, x, y):
    h = 1e-4
    gx, gy = f(x + h, y) - f(x - h, y), f(x, y + h) - f(x, y - h)
    n = math.hypot(gx, gy)
    return gx / n, gy / n


def crossings(f, point, lo, hi):
    """Parameters t in [lo, hi] at which F changes sign along point(t)."""
    ts = [lo + k * 0.25 for k in range(int((hi - lo) / 0.25) + 1)]
    return [
        bisect(lambda t: f(*point(t)) > 0, a, b)
        for a, b in zip(ts, ts[1:])
        if (f(*point(a)) > 0) != (f(*point(b)) > 0)
    ]


def lone_crossings(f, point, axis, lo, hi, gap):
    """Steep crossings with no other within `gap` mm, so a local probe meets one edge only."""
    found = []
    for t in crossings(f, point, lo, hi):
        x, y = point(t)
        near = crossings(f, point, t - gap, t + gap)
        if len(near) == 1 and abs(unit_normal(f, x, y)[axis]) > 0.9:
            found.append(t)
    return found


def lobe_center(edge, along, side=-1):
    """Center of a connector lobe; side -1 is inside the tile, 1 is beyond its edge."""
    nx, ny = EDGES[edge]
    out = HALF + side * LOBE_INSET
    return nx * out - ny * along, ny * out + nx * along


def lobe_radius(tris, edge, along, side, z):
    """Radius of a lobe measured along the tile edge, where no neck meets it."""
    nx, ny = EDGES[edge]
    cx, cy = lobe_center(edge, along, side)
    return bisect(lambda t: contains(tris, (cx - ny * t, cy + nx * t, z)), 0, CONNECTOR_WIDTH)


def gauge_back(length=CONNECTOR_LENGTH, clearance=CONNECTOR_CLEARANCE):
    """Back edge of a gauge bar: past the loosest pocket by a wall and the notches."""
    return GAUGE_FRONT + length / 2 + clearance + GAUGE_STEP + 4 * GAUGE_NOTCH


def notch_count(tris, x, y, z, reach):
    solid = [contains(tris, (x - reach + 0.25 * k, y, z)) for k in range(int(8 * reach) + 1)]
    return sum(1 for a, b in zip(solid, solid[1:]) if a and not b)


def z_range(tris):
    zs = [p[2] for t in tris for p in t]
    return min(zs), max(zs)


def pieces(tris):
    """Triangles grouped into connected bodies."""
    parent = {}

    def find(v):
        parent.setdefault(v, v)
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    keys = [[tuple(round(c, 4) for c in p) for p in t] for t in tris]
    for first, *others in keys:
        for other in others:
            parent[find(other)] = find(first)
    bodies = {}
    for t in keys:
        bodies.setdefault(find(t[0]), []).extend(t)
    return list(bodies.values())


def volume(tris):
    total = 0.0
    for a, b, c in tris:
        total += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        )
    return abs(total) / 6


@unittest.skipUnless(shutil.which("openscad"), "openscad binary not found on PATH")
class EquationTileTestCase(unittest.TestCase):
    def assertMatchesEquation(self, params, z, mirror=1, **extra):
        tris = render(**params, **extra)
        f = field_at(params)
        points = clear_points(f)
        self.assertGreater(len(points), 100)
        wrong = [(x, y) for x, y in points if contains(tris, (mirror * x, y, z)) != (f(x, y) > 0)]
        self.assertEqual(wrong, [], f"{len(wrong)} of {len(points)} points disagree with {params}")

    def test_relief_follows_each_equation(self):
        for params in (
            {},
            {"Power": 3},
            {"Phase": 90, "X_Frequency": 3},
            {"Equation": "rings", "Window_Span": 8},
            {"Equation": "chladni", "Window_Span": 6.2832, "X_Frequency": 1, "Y_Frequency": 3},
        ):
            with self.subTest(params=params):
                self.assertMatchesEquation(params, MID_FIGURE)

    def test_inlay_is_the_figure_mirrored(self):
        self.assertMatchesEquation({}, DEPTH / 2, mirror=-1, Part="inlay")

    def test_no_inlay_piece_is_smaller_than_min_feature(self):
        tris = render(Part="inlay", Window_Center_X=10, Window_Center_Y=10)
        for points in pieces(tris):
            size = [max(p[axis] for p in points) - min(p[axis] for p in points) for axis in (0, 1)]
            with self.subTest(at=points[0]):
                self.assertGreater(min(size), MIN_FEATURE - 0.05)

    def test_figure_follows_the_curve_up_to_the_tile_edge(self):
        params = {"Window_Center_X": 6, "Window_Center_Y": 4}
        tris = render(**params)
        f = field_at(params)
        for side in (-1, 1):
            x = side * (HALF - 0.05)
            found = lone_crossings(f, lambda t: (x, t), 1, -HALF + 2, HALF - 2, 1.5)
            self.assertGreater(len(found), 3)
            for y in found:
                with self.subTest(side=side, y=round(y, 2)):
                    edge = bisect(lambda t: contains(tris, (x, t, MID_FIGURE)), y - 1, y + 1)
                    self.assertAlmostEqual(edge, y, delta=0.1)

    def test_field_and_figure_fill_the_slab(self):
        total = volume(render(Part="field")) + volume(render(Part="figure"))
        self.assertAlmostEqual(total, TILE * TILE * THICKNESS, delta=1)

    def test_pocket_clears_inlay_by_inlay_clearance(self):
        f = field_at({})
        y = PROBE_Y
        found = lone_crossings(f, lambda t: (t, y), 0, 5, HALF - 5, 2)[:4]
        self.assertGreater(len(found), 1)
        for clearance in (0.1, 0.3):
            base = render(Part="base", Inlay_Clearance=clearance)
            inlay = render(Part="inlay", Inlay_Clearance=clearance)
            for x in found:
                with self.subTest(clearance=clearance, x=round(x, 2)):
                    pocket = bisect(lambda t: contains(base, (t, y, MID_FIGURE)), x - 1, x + 1)
                    insert = bisect(lambda t: contains(inlay, (-t, y, DEPTH / 2)), x - 1, x + 1)
                    gap = abs(pocket - insert) * abs(unit_normal(f, x, y)[0])
                    self.assertAlmostEqual(gap, clearance, delta=0.02)

    def test_each_part_fills_the_tile_at_its_height(self):
        heights = {
            "relief": (0, THICKNESS),
            "base": (0, THICKNESS),
            "inlay": (0, DEPTH),
            "field": (0, THICKNESS),
            "figure": (THICKNESS - DEPTH, THICKNESS),
        }
        for part, (bottom, top) in heights.items():
            with self.subTest(part=part):
                tris = render(Part=part)
                for axis in (0, 1):
                    values = [p[axis] for t in tris for p in t]
                    self.assertAlmostEqual(min(values), -HALF, delta=0.01)
                    self.assertAlmostEqual(max(values), HALF, delta=0.01)
                low, high = z_range(tris)
                self.assertAlmostEqual(low, bottom, places=4)
                self.assertAlmostEqual(high, top, places=4)

    def test_mosaic_windows_follow_the_equation_inside_the_tile(self):
        for cx in (-10, 10):
            for cy in (-10, 10):
                with self.subTest(center=(cx, cy)):
                    params = {"Window_Center_X": cx, "Window_Center_Y": cy}
                    self.assertMatchesEquation(params, MID_FIGURE)
                    tris = render(**params)
                    reach = max(abs(p[axis]) for t in tris for p in t for axis in (0, 1))
                    self.assertAlmostEqual(reach, HALF, delta=0.01)

    def test_line_reaches_the_tile_edge(self):
        params = {"Window_Center_X": 6, "Window_Center_Y": 4}
        tris = render(Style="line", **params)
        f = field_at(params)
        for side in (-1, 1):
            x = side * (HALF - 0.05)
            found = lone_crossings(f, lambda t: (x, t), 1, -HALF + 2, HALF - 2, 3)
            self.assertGreater(len(found), 3)
            for y in found:
                with self.subTest(side=side, y=round(y, 2)):
                    self.assertTrue(contains(tris, (x, y, MID_FIGURE)))

    def test_line_on_a_mosaic_seam_keeps_its_half(self):
        # The curve x = 0 is the left edge of this window, so half of the line falls on each side.
        tris = render(Style="line", Window_Center_X=10, Window_Center_Y=10)
        for y in range(-30, 41, 10):
            with self.subTest(y=y):
                self.assertTrue(contains(tris, (-HALF + LINE_WIDTH / 4, y, MID_FIGURE)))
                self.assertFalse(contains(tris, (-HALF + LINE_WIDTH, y, MID_FIGURE)))

    def test_line_grazing_the_edge_leaves_no_sliver(self):
        # The curve x = 0 runs 0.55 mm outside the left edge, so 0.05 mm of the line reaches inside.
        tris = render(Style="line", Window_Center_X=10.11, Window_Center_Y=10)
        for y in range(-30, 41, 10):
            with self.subTest(y=y):
                self.assertFalse(contains(tris, (-HALF + 0.02, y, MID_FIGURE)))

    def test_connector_sizes_bind_only_parts_with_connectors(self):
        self.assertTrue(render(Connector="keys", Min_Feature=2 * LINE_WIDTH))
        self.assertTrue(render(Part="inlay", Connector="keys", Connector_Length=4))

    def test_no_field_strip_thinner_than_min_feature_lines_the_edge(self):
        # The curve x = 0 runs 0.5 mm inside the left edge of this window.
        params = {"Window_Center_X": 9.9, "Window_Center_Y": 10}
        tris = render(**params)
        f = field_at(params)
        strip = [y for y in range(-40, 41, 5) if f(-HALF + 0.25, y) < 0 and clear_of_curve(f, -HALF + 3, y, 2)]
        self.assertGreater(len(strip), 5)
        for y in strip:
            with self.subTest(y=y):
                self.assertTrue(contains(tris, (-HALF + 0.25, y, MID_FIGURE)))

    def test_window_without_a_figure_is_a_plain_tile(self):
        tris = render(Equation="rings", Window_Span=1)
        self.assertAlmostEqual(z_range(tris)[1], THICKNESS - DEPTH, places=4)

    def test_region_style_takes_a_min_feature_above_line_width(self):
        self.assertTrue(render(Min_Feature=2 * LINE_WIDTH))

    def test_line_style_raises_only_the_curve(self):
        for width in (LINE_WIDTH, 2):
            tris = render(Style="line", Line_Width=width)
            f = field_at({})
            y = PROBE_Y
            found = lone_crossings(f, lambda t: (t, y), 0, 5, HALF - 5, 3)[:4]
            self.assertGreater(len(found), 1)
            for x in found:
                nx, ny = unit_normal(f, x, y)
                with self.subTest(width=width, x=round(x, 2)):
                    self.assertTrue(contains(tris, (x, y, MID_FIGURE)))
                    for side in (-width, width):
                        self.assertFalse(contains(tris, (x + side * nx, y + side * ny, MID_FIGURE)))

    def test_plain_tile_has_no_pockets(self):
        tris = render()
        for edge in EDGES:
            x, y = lobe_center(edge, EDGE_POSITIONS[0])
            with self.subTest(edge=edge):
                self.assertTrue(contains(tris, (x, y, POCKET_DEPTH / 2)))

    def test_keys_pocket_every_edge_from_below(self):
        for part in ("relief", "base", "field"):
            tris = render(Part=part, Connector="keys")
            self.assertEqual(shell_count(tris), 1)
            for edge in EDGES:
                for along in EDGE_POSITIONS:
                    x, y = lobe_center(edge, along)
                    with self.subTest(part=part, edge=edge, along=along):
                        self.assertFalse(contains(tris, (x, y, POCKET_DEPTH / 2)))
                        self.assertTrue(contains(tris, (x, y, POCKET_DEPTH + 0.3)))

    def test_keys_part_prints_two_keys_per_edge_position(self):
        tris = render(Part="keys", Connector="keys")
        bodies = pieces(tris)
        self.assertEqual(len(bodies), 2 * len(EDGE_POSITIONS))
        low, high = z_range(tris)
        self.assertAlmostEqual(low, 0, places=4)
        self.assertAlmostEqual(high, KEY_THICKNESS, places=4)
        for points in bodies:
            size = sorted(max(p[axis] for p in points) - min(p[axis] for p in points) for axis in (0, 1))
            self.assertAlmostEqual(size[0], CONNECTOR_WIDTH, delta=0.02)
            self.assertAlmostEqual(size[1], CONNECTOR_LENGTH, delta=0.02)

    def test_pocket_clears_a_lobe_by_connector_clearance(self):
        for clearance in (CONNECTOR_CLEARANCE, 0.3):
            tris = render(Connector="tabs", Connector_Clearance=clearance)
            tab = lobe_radius(tris, "east", EDGE_POSITIONS[0], 1, KEY_THICKNESS / 2)
            pocket = lobe_radius(tris, "west", EDGE_POSITIONS[0], -1, 0.75 * POCKET_DEPTH)
            with self.subTest(clearance=clearance):
                self.assertAlmostEqual(tab, CONNECTOR_WIDTH / 2, delta=0.03)
                self.assertAlmostEqual(-pocket + tab, -clearance, delta=0.03)

    def test_tabs_stand_on_two_edges_and_pockets_on_the_other_two(self):
        tris = render(Connector="tabs")
        self.assertEqual(shell_count(tris), 1)
        for along in EDGE_POSITIONS:
            for edge in ("east", "north"):
                x, y = lobe_center(edge, along, 1)
                with self.subTest(edge=edge, along=along):
                    self.assertTrue(contains(tris, (x, y, KEY_THICKNESS / 2)))
                    self.assertFalse(contains(tris, (x, y, KEY_THICKNESS + 0.1)))
                    self.assertTrue(contains(tris, (*lobe_center(edge, along), POCKET_DEPTH / 2)))
            for edge in ("west", "south"):
                with self.subTest(edge=edge, along=along):
                    self.assertFalse(contains(tris, (*lobe_center(edge, along), POCKET_DEPTH / 2)))
                    self.assertFalse(contains(tris, (*lobe_center(edge, along, 1), KEY_THICKNESS / 2)))

    def test_a_tab_lands_in_the_neighbors_pocket(self):
        tris = render(Connector="tabs")
        for edge, shift in (("east", (-TILE, 0)), ("north", (0, -TILE))):
            for along in EDGE_POSITIONS:
                x, y = lobe_center(edge, along, 1)
                with self.subTest(edge=edge, along=along):
                    self.assertFalse(contains(tris, (x + shift[0], y + shift[1], KEY_THICKNESS / 2)))

    def test_gauge_prints_two_bars_and_a_key_per_station(self):
        tris = render(Part="gauge")
        self.assertEqual(len(pieces(tris)), 2 + len(GAUGE_STATIONS))
        low, high = z_range(tris)
        self.assertAlmostEqual(low, 0, places=4)
        self.assertAlmostEqual(high, THICKNESS - DEPTH, places=4)

    def test_gauge_pockets_step_the_clearance_on_both_bars(self):
        tris = render(Part="gauge")
        z = 0.75 * POCKET_DEPTH
        for side in (1, -1):
            y = side * (GAUGE_FRONT + LOBE_INSET)
            for i, x in enumerate(GAUGE_STATIONS):
                radius = bisect(lambda t: contains(tris, (x + t, y, z)), 0, CONNECTOR_WIDTH)
                with self.subTest(side=side, station=i):
                    self.assertFalse(contains(tris, (x, y, z)))
                    self.assertTrue(contains(tris, (x, y, POCKET_DEPTH + 0.3)))
                    clearance = CONNECTOR_CLEARANCE + (i - 1) * GAUGE_STEP
                    self.assertAlmostEqual(radius - CONNECTOR_WIDTH / 2, clearance, delta=0.015)

    def test_gauge_stations_carry_one_to_three_notches(self):
        tris = render(Part="gauge")
        z = (THICKNESS - DEPTH) / 2
        for side in (1, -1):
            y = side * (gauge_back() - 0.5)
            for i, x in enumerate(GAUGE_STATIONS):
                with self.subTest(side=side, station=i):
                    self.assertEqual(notch_count(tris, x, y, z, 7), i + 1)

    def test_gauge_notches_stay_apart_and_clear_of_small_pockets(self):
        length, width = 6, 2
        tris = render(Part="gauge", Connector_Length=length, Connector_Width=width)
        back = gauge_back(length)
        z = 0.75 * POCKET_DEPTH
        for i, x in enumerate((-8 * GAUGE_NOTCH, 0, 8 * GAUGE_NOTCH)):
            with self.subTest(station=i):
                self.assertEqual(notch_count(tris, x, back - 0.5, z, 3.5), i + 1)
                self.assertTrue(contains(tris, (x, back - 2 * GAUGE_NOTCH, z)))

    def test_gauge_rejects_a_pocket_that_breaks_the_bar_edge(self):
        with self.assertRaises(RuntimeError):
            render(Part="gauge", Connector_Length=12.6, Connector_Width=6, Connector_Clearance=0.28)

    def test_gauge_ignores_the_tile_connector_count(self):
        self.assertTrue(render(Part="gauge", Connector_Count=6))


if __name__ == "__main__":
    unittest.main()
