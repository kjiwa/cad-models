include <BOSL2/std.scad>
include <flower_garden/flower_garden.scad>

/**
 * Fit gauge for the Doloowee Flower Garden peg and socket: a bar of five tapered sockets,
 * five lying pegs on handles and five upright pegs on pads. A peg's printed size depends on
 * its orientation, so read the set that matches how the part will print. Each station steps the
 * diameter by Fit_Step around nominal and carries one to five notches, three being nominal.
 * Print as modeled, without supports. All dimensions are in millimeters.
 */

/* [Gauge] */
// Diameter step between neighboring sockets and between neighboring pegs
Fit_Step = 0.2;

// Length of the stem under each upright peg
Stem_Length = 12;

/* [Hidden] */
$fn = 64;

stations = 5;
pitch = 14;
bar_position = 28;
bar_width = 14;
bar_rounding = 1.5;
handle_width = 11;
handle_depth = 10;
handle_height = 9;
handle_rounding = 1;
peg_overlap = 0.15;
pad_position = -23;
pad_width = 12.5;
pad_depth = 20;
pad_height = 3;
pad_rounding = 0.5;
notch_width = 1;
notch_depth = 0.8;
notch_pitch = 2;
join = 0.01;

assert(Fit_Step > 0 && Fit_Step <= 0.3, "Fit_Step must be positive and at most 0.3");
assert(Stem_Length >= 2 * STEM_ROOT_FILLET, "Stem_Length must be at least twice the stem root fillet");

function station_x(i) = (i - (stations - 1) / 2) * pitch;
function station_fit(i) = (i - (stations - 1) / 2) * Fit_Step;

// Vertical grooves in a face at y = 0, centered on x = 0
module Notches(count, height) {
  for (k = [0:count - 1])
    translate([(k - (count - 1) / 2) * notch_pitch, 0, -join])
      cuboid([notch_width, 2 * notch_depth, height + 2 * join], anchor = BOTTOM);
}

module Socket_Station(i) {
  translate([station_x(i), 0, SOCKET_DEPTH]) mirror([0, 0, 1]) fg_socket(fit = station_fit(i));
  translate([station_x(i), -bar_width / 2, 0]) Notches(i + 1, SOCKET_DEPTH);
}

module Socket_Bar() {
  difference() {
    cuboid([stations * pitch, bar_width, SOCKET_DEPTH], rounding = bar_rounding, except = BOTTOM, anchor = BOTTOM);
    for (i = [0:stations - 1]) Socket_Station(i);
  }
}

// A peg on its two lower rib crests: the axis drops toward the tip so both crests lie on the bed
module Lying_Peg(fit) {
  lower_rib = 45;
  slope = atan((PEG_SHOULDER_DIAMETER - PEG_TIP_DIAMETER) / 2 / PEG_LENGTH * cos(lower_rib));
  translate([0, -peg_overlap, fg_peg_diameter(0, fit) / 2 * cos(lower_rib)])
    rotate([-slope, 0, 0]) rotate([-90, 0, 0]) rotate([0, 0, lower_rib]) fg_peg(fit = fit);
}

// The handle's front face stops the peg at its shoulder
module Handle(i) {
  difference() {
    translate([0, -handle_depth / 2, 0])
      cuboid([handle_width, handle_depth, handle_height], rounding = handle_rounding, except = BOTTOM, anchor = BOTTOM);
    translate([0, -handle_depth, 0]) Notches(i + 1, handle_height);
  }
}

module Peg_Key(i) {
  Handle(i);
  difference() {
    Lying_Peg(station_fit(i));
    cuboid([pitch, 3 * PEG_LENGTH, PEG_SHOULDER_DIAMETER], anchor = TOP);
  }
}

module Peg_Keys() {
  for (i = [0:stations - 1]) translate([station_x(i), 0, 0]) Peg_Key(i);
}

module Upright_Peg(i) {
  difference() {
    cuboid([pad_width, pad_depth, pad_height], rounding = pad_rounding, except = BOTTOM, anchor = BOTTOM);
    translate([0, -pad_depth / 2, 0]) Notches(i + 1, pad_height);
  }
  up(pad_height) fg_stem(Stem_Length);
  up(pad_height + Stem_Length) fg_peg(fit = station_fit(i));
}

module Upright_Pegs() {
  for (i = [0:stations - 1]) translate([station_x(i), pad_position, 0]) Upright_Peg(i);
}

translate([0, bar_position, 0]) Socket_Bar();
Peg_Keys();
Upright_Pegs();
