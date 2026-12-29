include <BOSL2/std.scad>
include <BOSL2/rounding.scad>
include <flower_garden/flower_garden.scad>

/**
 * Base tile for the Doloowee Flower Garden set: a solid slab with a grid of tapered holes that
 * take the set's pegs. Print as modeled, top face down, without supports. All dimensions are in
 * millimeters.
 */

/* [Grid] */
// Number of holes across the tile
Columns = 3; // [1:6]

// Number of holes along the tile
Rows = 3; // [1:6]

/* [Fit] */
// Diametral fit added to the holes, larger for looser
Socket_Fit = 0;

/* [Hidden] */
$fn = 64;

// Height of the set's own base
tile_height = 12;
corner_radius = 8;
edge_rounding = 1.4;
// Longer than any line inside the small parts test cylinder, 57.15 deep and 31.75 wide, so no tile fits in it
min_span = 66;

tile = BASE_HOLE_PITCH * [Columns, Rows];
span = norm(tile - 2 * corner_radius * [1, 1]) + 2 * corner_radius;

// A peg is longer than the tile is tall. The holes are narrowed so its tip stops level with the underside.
seat_fit = -(PEG_LENGTH - tile_height) * PEG_TAPER;

module Check_Grid() {
  assert(span >= min_span, str("Columns by Rows must be at least 2 by 2 or 3 by 1, for a tile at least ", min_span, " corner to corner"));
}

module Slab() {
  offset_sweep(rect(tile, rounding = corner_radius), height = tile_height, bottom = os_teardrop(r = edge_rounding), top = os_circle(r = edge_rounding));
}

module Holes() {
  grid_copies(spacing = BASE_HOLE_PITCH, n = [Columns, Rows])
    fg_socket(fit = Socket_Fit + seat_fit, depth = tile_height);
}

// Top face and hole mouths on the bed
module Base() {
  Check_Grid();
  difference() {
    Slab();
    Holes();
  }
}

Base();
