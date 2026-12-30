include <BOSL2/std.scad>
include <flower_garden/flower_garden.scad>

/**
 * Jig for trimming a snapped stem of the Doloowee Flower Garden set to length: the stem lies from
 * a cone that enters the socket mouth to a slotted foot, whose outer face is where the stem ends.
 * Print as modeled, without supports. All dimensions are in millimeters.
 */

/* [Stem] */
// Length of the trimmed stem from the socket rim
Trim_Length = 31.5;

// Stem diameter where it leaves the foot, 6 from the trimmed end
Stem_Diameter = 10;

/* [Hidden] */
$fn = 64;

foot_thickness = 6;
foot_width = 40;
height = 34;
axis_height = 17;
channel_clearance = 0.3;
stop_width = 10;
stop_thickness = 8;
// 0.1 each for the calipers and the printer, and 0.1 spare
cone_clearance = 0.3;
cone_diameter = SOCKET_MOUTH_DIAMETER - cone_clearance;
cone_height = 2;
beam_width = 14;
// Under a 20 N press the stop rocks 0.4 on a beam 4 tall and 0.05 on one 8 tall
beam_height = 8;
min_wall = 3;
// The stem swells toward the socket rim, so it needs this much over the beam at the foot
beam_gap = 3;
corner_radius = 3;
// Keeps elephant foot off the reference face
bed_chamfer = 0.5;

channel_diameter = Stem_Diameter + channel_clearance;
max_channel_diameter = 2 * min(foot_width / 2 - min_wall, axis_height - beam_height - beam_gap);
length = Trim_Length + stop_thickness;

module Check_Jig() {
  assert(Trim_Length > foot_thickness + cone_height, str("Trim_Length must be over ", foot_thickness + cone_height, " to clear the foot and the cone"));
  assert(Stem_Diameter > 0, "Stem_Diameter must be positive");
  assert(channel_diameter <= max_channel_diameter, str("Stem_Diameter must be at most ", max_channel_diameter - channel_clearance, " to leave the foot its walls and clear the beam"));
}

// Upright block from x to x + thickness, its far corners rounded so the face at x stays whole
module Block(x, thickness, width) {
  right(x)
    linear_extrude(height)
      rect([thickness, width], rounding = [corner_radius, 0, 0, corner_radius], anchor = LEFT);
}

module Beam() {
  cuboid([length - corner_radius, beam_width, beam_height], anchor = LEFT + BOTTOM);
}

// Cutter: round bottom on the stem axis, open to the top
module Channel() {
  e = 0.01;
  translate([-e, 0, axis_height]) {
    cyl(d = channel_diameter, h = foot_thickness + 2 * e, orient = RIGHT, anchor = BOTTOM);
    cuboid([foot_thickness + 2 * e, channel_diameter, height - axis_height + e], anchor = LEFT + BOTTOM);
  }
}

module Bed_Chamfer() {
  side = bed_chamfer * sqrt(2);
  yrot(45) cuboid([side, foot_width + 1, side]);
}

module Cone() {
  translate([Trim_Length, 0, axis_height])
    cyl(d1 = cone_diameter - 2 * cone_height, d2 = cone_diameter, h = cone_height, orient = RIGHT, anchor = TOP);
}

module Jig() {
  Check_Jig();
  difference() {
    union() {
      Block(0, foot_thickness, foot_width);
      Beam();
      Block(Trim_Length, stop_thickness, stop_width);
      Cone();
    }
    Channel();
    Bed_Chamfer();
  }
}

Jig();
