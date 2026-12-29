include <BOSL2/std.scad>
include <BOSL2/rounding.scad>
include <flower_garden/flower_garden.scad>

/**
 * Stacking flower, leaf and platform pieces for the Doloowee Flower Garden set: a head with a
 * socket in its middle and a column that ends in a peg. Print as modeled, head down and peg up,
 * without supports. All dimensions are in millimeters.
 */

/* [Style] */
// Piece to print
Style = "flower"; // [flower: Flower, leaf: Leaf, platform: Platform]

/* [Head] */
// Diameter across the petals or leaves
Head_Diameter = 72;

// Number of petals on the flower
Petal_Count = 6; // [4:8]

// Number of leaves on the leaf
Leaf_Count = 2; // [2:4]

/* [Fit] */
// Diametral fit added to the peg, larger for tighter
Peg_Fit = 0;

// Diametral fit added to the socket bore, larger for looser
Socket_Fit = 0;

/* [Hidden] */
$fn = 64;

head_thickness = 3;
edge_rounding = 1.4;
top_rounding = 0.5;
inside_radius = 2;
column_fillet = 2;
socket_wall = 2;
hub_margin = 1.5;
groove_depth = 0.6;
groove_width = 1.2;
groove_wall = 2;
tip_margin = 4;
petal_waist = 0.75;
petal_sharpness = 2;
// Half angle of the point at each end of a leaf, before the tip is rounded
leaf_point_angle = 50;
leaf_tip_radius = 2.5;
// Share of the head radius a leaf reaches back past the socket, so the leaves cover the hub
leaf_base = 0.3;
// Points around a lobed outline, split evenly between the lobes
outline_samples = 240;
// Close enough to keep a rounded leaf tip to its radius
outline_spacing = 0.75;
// Longer than any line inside the small parts test cylinder, 57.15 deep and 31.75 wide, so no head fits in it
min_head = 66;
join = 0.01;

column = SOCKET_MOUTH_DIAMETER + 2 * socket_wall;
hub_radius = column / 2 + column_fillet + hub_margin;
groove_start = SOCKET_MOUTH_DIAMETER / 2 + groove_wall + groove_width / 2;
groove_end = Head_Diameter / 2 - tip_margin - groove_width / 2;

// The plate reaches far enough past the outer bosses for their fillets to land inside its rounded edge
platform_diameter = 2 * (BASE_HOLE_PITCH + column / 2 + column_fillet + edge_rounding);

module Check_Head() {
  assert(Style == "platform" || Head_Diameter >= min_head, str("Head_Diameter must be at least ", min_head));
  assert(Petal_Count >= 4 && Petal_Count <= 8, "Petal_Count must be from 4 to 8");
  assert(Leaf_Count >= 2 && Leaf_Count <= 4, "Leaf_Count must be from 2 to 4");
}

// One lobe per count, the first centered on +X
function lobes(count, inner, outer, sharpness) =
  let (total = 2 * count * ceil(outline_samples / 2 / count))
  [
    for (i = [0:total - 1])
      let (angle = i * 360 / total)
      (inner + (outer - inner) * pow(abs(cos(count * angle / 2)), sharpness)) * [cos(angle), sin(angle)]
  ];

// Distance from the origin, inside a disc centered at [x, y], to the edge of the disc along angle
function disc_edge(angle, x, y, radius) =
  x * cos(angle) + y * sin(angle) + sqrt(radius ^ 2 - (x * sin(angle) - y * cos(angle)) ^ 2);

// A leaf is the lens between two discs, with its points on the X axis at reach and at -back
function leaf_edge(angle, reach, back) =
  let (
    half = (reach + back) / 2,
    middle = (reach - back) / 2,
    offset = half / tan(leaf_point_angle),
    radius = half / sin(leaf_point_angle)
  )
  min(disc_edge(angle, middle, offset, radius), disc_edge(angle, middle, -offset, radius));

// One leaf per count, the first pointing along +X, drawn smaller by the tip radius that blunted() adds back
function leaves(count, outer) =
  let (
    span = 360 / count,
    total = 2 * count * ceil(outline_samples / 2 / count)
  )
  [
    for (i = [0:total - 1])
      let (angle = i * 360 / total, local = (angle + span / 2) % span - span / 2)
      (max(hub_radius, leaf_edge(local, outer, leaf_base * outer)) - leaf_tip_radius) * [cos(angle), sin(angle)]
  ];

// Growing the outline rounds every outside corner to the tip radius
function blunted(path) = offset(path, r = leaf_tip_radius, closed = true);

// Growing and then shrinking the outline opens every inside corner to the inside radius. The offsets can leave
// segments short enough to fold the sweep of the edge rounding over, so the result is resampled to even spacing.
function softened(path) =
  let (opened = offset(offset(path, r = inside_radius, closed = true), r = -inside_radius, closed = true))
  resample_path(opened, spacing = outline_spacing, closed = true);

// The outlines are evenly spaced and every outward corner is wider than the edge rounding, so the slow validity
// check of the sweep is not needed
module Slab(outline) {
  offset_sweep(outline, height = head_thickness, bottom = os_teardrop(r = edge_rounding), top = os_circle(r = edge_rounding), check_valid = false);
}

// Datum: foot at z = 0, axis on Z. The fillet spreads onto the plate under it.
module Post(height) {
  cyl(d = column, h = height, rounding1 = -column_fillet, rounding2 = top_rounding, anchor = BOTTOM);
}

// Cutter for one rounded groove per lobe in the bed face
module Grooves(count) {
  for (i = [0:count - 1])
    rotate(i * 360 / count)
      down(join) linear_extrude(groove_depth + join)
          hull() for (x = [groove_start, groove_end]) right(x) circle(d = groove_width);
}

module Lobed_Head(count, outline) {
  difference() {
    Slab(softened(outline));
    Grooves(count);
  }
}

module Head() {
  outer = Head_Diameter / 2;
  if (Style == "leaf") Lobed_Head(Leaf_Count, blunted(leaves(Leaf_Count, outer)));
  else if (Style == "platform") Slab(circle(d = platform_diameter));
  else Lobed_Head(Petal_Count, lobes(Petal_Count, petal_waist * outer, outer, petal_sharpness));
}

module Around_Platform() {
  for (i = [0:5])
    rotate(i * 60) right(BASE_HOLE_PITCH) children();
}

module Bosses() {
  if (Style == "platform")
    Around_Platform() up(head_thickness - join) Post(SOCKET_DEPTH - head_thickness + join);
}

module Sockets() {
  fg_socket(fit = Socket_Fit);
  if (Style == "platform") Around_Platform() fg_socket(fit = Socket_Fit);
}

// Head face and socket mouths on the bed, peg up
module Stackable() {
  Check_Head();
  difference() {
    union() {
      Head();
      up(head_thickness - join) Post(STACK_PITCH - head_thickness + join);
      Bosses();
    }
    Sockets();
  }
  up(STACK_PITCH) fg_peg(fit = Peg_Fit);
}

Stackable();
