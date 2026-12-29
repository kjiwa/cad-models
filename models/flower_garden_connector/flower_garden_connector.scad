include <BOSL2/std.scad>
include <BOSL2/rounding.scad>
include <flower_garden/flower_garden.scad>

/**
 * Flat bar connectors for the Doloowee Flower Garden set: a peg on one end and a socket in the
 * end of each leg, to add height, lean a stack or branch a stem. Print lying as modeled,
 * without supports. All dimensions are in millimeters.
 */

/* [Part] */
// Connector to print
Part = "extender"; // [extender: Extender, elbow: Elbow, splitter: Splitter]

/* [Stem] */
// Length from the peg shoulder to a socket mouth along the centerline
Stem_Length = 60;

/* [Elbow] */
// Angle the upper half of the elbow leans from the lower half
Bend_Angle = 30; // [0:90]

/* [Splitter] */
// Number of branches on the splitter
Branch_Count = 2; // [2:3]

// Angle between neighboring branches of the splitter
Branch_Angle = 60; // [60:90]

/* [Fit] */
// Diametral fit added to the peg, larger for tighter
Peg_Fit = 0;

// Diametral fit added to the socket bore, larger for looser
Socket_Fit = 0;

/* [Hidden] */
$fn = 64;

edge_rounding = 1.5;
edge_margin = 0.5;
inside_radius = 3;
outside_radius = 8;
socket_floor = 2;

thickness = fg_lying_thickness(edge_rounding, edge_margin);
width = thickness;
leg = SOCKET_DEPTH + socket_floor;

// Every leg leaves the junction, half way up the stem, at an angle from +Y toward +X
junction = [0, Stem_Length / 2];
reach = Stem_Length / 2;
angles = Part == "elbow" ? [Bend_Angle]
  : Part == "splitter" ? [for (i = [0:Branch_Count - 1]) ((Branch_Count - 1) / 2 - i) * Branch_Angle]
  : [0];

// The splitter keeps neighboring branch centerlines a bar width apart where their sockets end
min_stem_length = Part == "splitter" ? 2 * (SOCKET_DEPTH + width / (2 * sin(Branch_Angle / 2)))
  : Part == "elbow" ? 2 * leg
  : leg;

module Check_Angles() {
  assert(Bend_Angle >= 0 && Bend_Angle <= 90, "Bend_Angle must be from 0 to 90");
  assert(Branch_Count == 2 || Branch_Count == 3, "Branch_Count must be 2 or 3");
  assert(Branch_Angle >= 60 && Branch_Angle <= 90, "Branch_Angle must be from 60 to 90");
}

module Check_Length() {
  assert(Stem_Length >= min_stem_length, str("Stem_Length must be at least ", ceil(min_stem_length), " to hold the sockets of this ", Part));
}

function heading(angle) = [sin(angle), cos(angle)];

function mouth_corners(angle) =
  let (end = junction + reach * heading(angle), side = width / 2 * [cos(angle), -sin(angle)])
  [[end + side, edge_rounding], [end - side, edge_rounding]];

// Corner where the side walls of two neighboring legs meet, given their directions from +X. Straight walls have none.
function junction_corner(from, to) =
  let (gap = to - from, middle = (from + to) / 2)
  abs(gap - 180) < 0.01 ? []
  : [[junction + width / 2 / sin(gap / 2) * [cos(middle), sin(middle)], gap < 180 ? inside_radius : outside_radius]];

// The trunk runs down from the junction, and the legs follow it from right to left
directions = [-90, for (angle = angles) 90 - angle, 270];

// The outline runs counterclockwise from the right corner of the peg face: each entry is a point and its radius
corners = [
  [[width / 2, 0], edge_rounding],
  for (i = idx(angles)) each concat(junction_corner(directions[i], directions[i + 1]), mouth_corners(angles[i])),
  each junction_corner(directions[len(angles)], directions[len(angles) + 1]),
  [[-width / 2, 0], edge_rounding]
];

module Body() {
  outline = round_corners([for (c = corners) c[0]], radius = [for (c = corners) c[1]]);
  offset_sweep(outline, height = thickness, bottom = os_teardrop(r = edge_rounding), top = os_circle(r = edge_rounding));
}

module Sockets() {
  for (angle = angles)
    translate(concat(junction + reach * heading(angle), thickness / 2)) rotate(-angle) fg_lying_socket(fit = Socket_Fit);
}

module Connector() {
  Check_Angles();
  Check_Length();
  difference() {
    Body();
    Sockets();
  }
  fg_lying_peg_root(edge_rounding);
  rotate(180) fg_lying_peg(fit = Peg_Fit);
}

Connector();
