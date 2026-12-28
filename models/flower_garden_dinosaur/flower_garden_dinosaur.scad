include <BOSL2/std.scad>
include <BOSL2/rounding.scad>
include <flower_garden/flower_garden.scad>
include <components/outlines.scad>

/**
 * Flat, chunky dinosaur for the Doloowee Flower Garden set, with a peg under one foot and
 * sockets for flowers in its back. Print lying as modeled, without supports. All dimensions
 * are in millimeters.
 */

/* [Dinosaur] */
// Dinosaur to print
Species = "stegosaurus"; // [stegosaurus: Stegosaurus, tyrannosaurus: Tyrannosaurus, triceratops: Triceratops, sauropod: Sauropod]

// Length from nose to tail
Length = 100;

/* [Fit] */
// Diametral fit added to the peg, larger for tighter
Peg_Fit = 0;

// Diametral fit added to the socket bore, larger for looser
Socket_Fit = 0;

/* [Hidden] */
$fn = 64;

edge_rounding = 1.5;
edge_margin = 0.5;
groove_width = 1.2;
groove_depth = 0.6;
eye_diameter = 5;
eye_depth = 1;
min_wall = 2;
min_corner_radius = 2;
join = 0.01;

thickness = SOCKET_MOUTH_DIAMETER + 2 * (SOCKET_MOUTH_CHAMFER + edge_rounding + edge_margin);
size = Length / 100;

figure = Species == "tyrannosaurus" ? TYRANNOSAURUS
  : Species == "triceratops" ? TRICERATOPS
  : Species == "sauropod" ? SAUROPOD
  : STEGOSAURUS;
corners = figure[0];
sockets = figure[1];
land_half_width = figure[2];
eye = figure[3];
grooves = figure[4];

min_length = 100 * (SOCKET_MOUTH_DIAMETER / 2 + min_wall) / land_half_width;

module Check_Length() {
  assert(Length >= min_length, str("Length must be at least ", ceil(min_length), " to keep a socket wall of ", min_wall));
}

// The outline runs counterclockwise, so a left turn is a corner that sticks out
function sticks_out(i) =
  let (n = len(corners), a = corners[(i + n - 1) % n], b = corners[i], c = corners[(i + 1) % n])
  cross([b.x - a.x, b.y - a.y], [c.x - b.x, c.y - b.y]) > 0;

// A corner that sticks out keeps the minimum radius at a short Length; a valley scales with the outline
function corner_radius(i) = sticks_out(i) ? max(min_corner_radius, size * corners[i][2]) : size * corners[i][2];

module Body() {
  outline = round_corners([for (c = corners) size * [c.x, c.y]], radius = [for (i = idx(corners)) corner_radius(i)]);
  offset_sweep(outline, height = thickness, bottom = os_teardrop(r = edge_rounding), top = os_circle(r = edge_rounding));
}

// Cuts the 2D children to one depth into the bed face and the upper face
module Both_Faces(depth) {
  down(join) linear_extrude(depth + join) children();
  up(thickness - depth) linear_extrude(depth + join) children();
}

module Details() {
  Both_Faces(eye_depth) translate(size * eye) circle(d = eye_diameter);
  Both_Faces(groove_depth) for (groove = grooves) stroke(size * groove, width = groove_width);
}

module Sockets() {
  for (mouth = sockets)
    translate([size * mouth.x, size * mouth.y, thickness / 2]) fg_lying_socket(fit = Socket_Fit);
}

// The lower edge rounding would otherwise leave a notch under the root of the peg
module Peg_Root() {
  cuboid([PEG_SHOULDER_DIAMETER, edge_rounding, edge_rounding], anchor = FRONT + BOTTOM);
}

module Dinosaur() {
  Check_Length();
  difference() {
    Body();
    Details();
    Sockets();
  }
  Peg_Root();
  rotate(180) fg_lying_peg(fit = Peg_Fit);
}

Dinosaur();
