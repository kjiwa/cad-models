/**
 * Replacement base plate for a Makita trim router (RT0700C, RT0701C, XTR01Z), with an
 * opening wide enough for a 1-1/4" bit. The bit axis is at the origin, the flat edge
 * faces -Y, and the workpiece face sits at Z=0 on the print bed. Four M4 screws
 * fix the plate to the router base, in seats for flat (countersunk) heads or for pan,
 * button or socket cap heads (counterbored). All dimensions are in millimeters.
 */

/* [Plate] */
// Plate outside diameter
Plate_Diameter = 88.9;

// Distance from the bit axis to the flat edge (0 to disable)
Flat_Distance = 39.25;

// Plate thickness
Plate_Thickness = 6;

// Chamfer on the top and bottom outer edges (0 to disable)
Edge_Chamfer = 0.6;

/* [Opening] */
// Diameter of the bit opening, at least the bit diameter plus 3 (37 clears the 36 opening in the router base)
Opening_Diameter = 37;

/* [Screw Holes] */
// Distance between the two screws nearest the flat
Near_Screw_Spacing = 54;

// Distance from the bit axis to the two screws nearest the flat
Near_Screw_Distance = 19;

// Distance between the two screws farthest from the flat
Far_Screw_Spacing = 56;

// Distance from the bit axis to the two screws farthest from the flat
Far_Screw_Distance = 26;

// Screw shank hole diameter
Screw_Hole_Diameter = 4.5;

// Screw head style
Screw_Head_Style = "flat"; // [flat: Flat (countersunk), pan: Pan, button or socket cap (counterbored)]

// Screw head diameter across the top, as measured
Screw_Head_Diameter = 7.5;

// Screw head height as measured, which sets the counterbore depth of pan heads
Screw_Head_Height = 2.2;

// Depth of the screw head top below the workpiece face
Screw_Head_Inset = 1;

/* [Hidden] */
$fn = 128;

epsilon = 0.01;
min_wall = 1;
// The stock plate has an 8.5 mouth on a 7.5 head
head_clearance = 1;
mouth_diameter = Screw_Head_Diameter + head_clearance;
seat_radius = mouth_diameter / 2;
// A 90 degree countersink changes radius by as much as it changes depth
mouth_depth = Screw_Head_Inset - head_clearance / 2;
cone_height = (mouth_diameter - Screw_Hole_Diameter) / 2;
seat_depth = Screw_Head_Style == "flat" ? mouth_depth + cone_height : Screw_Head_Inset + Screw_Head_Height;
screw_positions = [
  [-Near_Screw_Spacing / 2, -Near_Screw_Distance],
  [Near_Screw_Spacing / 2, -Near_Screw_Distance],
  [-Far_Screw_Spacing / 2, Far_Screw_Distance],
  [Far_Screw_Spacing / 2, Far_Screw_Distance],
];
nearest_head_edge = min([for (p = screw_positions) norm(p)]) - seat_radius;
farthest_head_edge = max([for (p = screw_positions) norm(p)]) + seat_radius;
edge_margin = Edge_Chamfer + min_wall;

assert(Opening_Diameter / 2 + min_wall <= nearest_head_edge, "Opening_Diameter leaves less than 1 mm before the nearest screw head");
assert(Screw_Head_Diameter > Screw_Hole_Diameter, "Screw_Head_Diameter must be greater than Screw_Hole_Diameter");
assert(Screw_Head_Style == "flat" || Screw_Head_Style == "pan", "Screw_Head_Style must be flat or pan");
assert(Screw_Head_Height > 0, "Screw_Head_Height must be greater than 0");
assert(Screw_Head_Inset >= 0, "Screw_Head_Inset must not be negative");
assert(seat_depth + min_wall <= Plate_Thickness, "Less than 1 mm of plate under the screw head seat: reduce Screw_Head_Inset or Screw_Head_Height, or increase Plate_Thickness");
assert(Edge_Chamfer >= 0, "Edge_Chamfer must not be negative");
assert(2 * Edge_Chamfer < Plate_Thickness, "Edge_Chamfer is too large for Plate_Thickness");
assert(farthest_head_edge + edge_margin <= Plate_Diameter / 2, "Screw heads must lie at least 1 mm inside Plate_Diameter and its chamfer");
assert(Flat_Distance == 0 || Near_Screw_Distance + seat_radius + edge_margin <= Flat_Distance, "Near screw heads must lie at least 1 mm inside the flat and its chamfer");

module Outline() {
  intersection() {
    circle(d = Plate_Diameter);
    if (Flat_Distance > 0) {
      translate([-Plate_Diameter / 2, -Flat_Distance]) square([Plate_Diameter, Flat_Distance + Plate_Diameter / 2]);
    }
  }
}

module Blank() {
  hull() {
    linear_extrude(Plate_Thickness) offset(delta = -Edge_Chamfer) Outline();
    translate([0, 0, Edge_Chamfer]) linear_extrude(Plate_Thickness - 2 * Edge_Chamfer) Outline();
  }
}

module FlatHeadSeat() {
  if (mouth_depth >= 0) {
    translate([0, 0, -epsilon]) cylinder(d = mouth_diameter, h = mouth_depth + epsilon);
  }
  translate([0, 0, mouth_depth]) cylinder(d1 = mouth_diameter, d2 = Screw_Hole_Diameter, h = cone_height);
}

module PanHeadSeat() {
  translate([0, 0, -epsilon]) cylinder(d = mouth_diameter, h = seat_depth + epsilon);
}

module ScrewHole() {
  translate([0, 0, -epsilon]) cylinder(d = Screw_Hole_Diameter, h = Plate_Thickness + 2 * epsilon);
  if (Screw_Head_Style == "flat") {
    FlatHeadSeat();
  } else {
    PanHeadSeat();
  }
}

module ScrewHoles() {
  for (p = screw_positions) {
    translate(p) ScrewHole();
  }
}

module BasePlate() {
  difference() {
    Blank();
    translate([0, 0, -epsilon]) cylinder(d = Opening_Diameter, h = Plate_Thickness + 2 * epsilon);
    ScrewHoles();
  }
}

BasePlate();
