/**
 * Replacement base plate for a Makita trim router (RT0700C, RT0701C, XTR01Z), with an
 * opening wide enough for a 1-1/4" bit. The bit axis is at the origin, the flat edge
 * faces -Y, and the workpiece face sits at Z=0 on the print bed. Four countersunk M4
 * screws fix the plate to the router base. All dimensions are in millimeters.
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

// Countersink diameter at the workpiece face
Screw_Head_Diameter = 8.5;

// Depth of the straight head recess before the 90 degree countersink
Screw_Head_Recess = 1.25;

/* [Hidden] */
$fn = 128;

epsilon = 0.01;
min_wall = 1;
head_radius = Screw_Head_Diameter / 2;
cone_height = (Screw_Head_Diameter - Screw_Hole_Diameter) / 2;
screw_positions = [
  [-Near_Screw_Spacing / 2, -Near_Screw_Distance],
  [Near_Screw_Spacing / 2, -Near_Screw_Distance],
  [-Far_Screw_Spacing / 2, Far_Screw_Distance],
  [Far_Screw_Spacing / 2, Far_Screw_Distance],
];
nearest_head_edge = min([for (p = screw_positions) norm(p)]) - head_radius;
farthest_head_edge = max([for (p = screw_positions) norm(p)]) + head_radius;
edge_margin = Edge_Chamfer + min_wall;

assert(Opening_Diameter / 2 + min_wall <= nearest_head_edge, "Opening_Diameter leaves less than 1 mm before the nearest screw head");
assert(Screw_Head_Diameter > Screw_Hole_Diameter, "Screw_Head_Diameter must be greater than Screw_Hole_Diameter");
assert(Screw_Head_Recess >= 0, "Screw_Head_Recess must not be negative");
assert(Screw_Head_Recess + cone_height < Plate_Thickness, "Screw_Head_Recess plus the countersink must be less than Plate_Thickness");
assert(Edge_Chamfer >= 0, "Edge_Chamfer must not be negative");
assert(2 * Edge_Chamfer < Plate_Thickness, "Edge_Chamfer is too large for Plate_Thickness");
assert(farthest_head_edge + edge_margin <= Plate_Diameter / 2, "Screw heads must lie at least 1 mm inside Plate_Diameter and its chamfer");
assert(Flat_Distance == 0 || Near_Screw_Distance + head_radius + edge_margin <= Flat_Distance, "Near screw heads must lie at least 1 mm inside the flat and its chamfer");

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

module ScrewHole() {
  translate([0, 0, -epsilon]) cylinder(d = Screw_Hole_Diameter, h = Plate_Thickness + 2 * epsilon);
  translate([0, 0, -epsilon]) cylinder(d = Screw_Head_Diameter, h = Screw_Head_Recess + epsilon);
  translate([0, 0, Screw_Head_Recess]) cylinder(d1 = Screw_Head_Diameter, d2 = Screw_Hole_Diameter, h = cone_height);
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
