/**
 * Flush trim base for a DeWalt DW618 router on its fixed base: a plate cut from sheet
 * stock, and the printed jig that lays out its holes. The bit axis is at the origin, the
 * plate's tail runs toward +Y, and the reference face that rides the panel is at Z=0. The
 * relief in front of the shoulder lets proud edge banding pass under the bit. The jig is
 * modelled as printed, flat face down and lips up. All dimensions are in millimeters.
 */

/* [Part] */
// Part to render
Part = "jig"; // [jig: Jig, plate: Plate, layout: Layout, assembly: Assembly]

/* [Plate] */
// Plate width
Plate_Width = 152.4;

// Plate length
Plate_Length = 381;

// Plate thickness
Plate_Thickness = 12;

// Distance from the front end to the bit axis
Bit_Distance = 76.2;

// Radius of the plate corners
Corner_Radius = 6;

/* [Relief] */
// Depth of the relief cut into the reference face around the bit
Relief_Depth = 3;

// Distance from the bit axis back to the shoulder where the reference surface starts
Shoulder_Distance = 20;

// Diameter of the bit hole
Bit_Hole_Diameter = 34.925;

/* [Handle] */
// Distance from the bit axis back to the handle bolt (0 to disable)
Handle_Distance = 250;

// Handle bolt hole diameter
Handle_Bolt_Diameter = 6.5;

/* [Jig] */
// Jig thickness
Jig_Thickness = 5;

// Height of the lips that hook over the plate edges
Lip_Height = 8;

// Width of the lips
Lip_Width = 6;

// Diameter of the marking holes
Marking_Hole_Diameter = 3.4;

/* [Screw Holes] */
// Diameter of the circle through the four sub-base screws
Screw_Circle_Diameter = 132;

// Angle of the first screw from the plate's width axis
Screw_Angle = 45; // [0:0.5:89.5]

// Screw shank hole diameter
Screw_Hole_Diameter = 5.556;

// Diameter of the counterbore for the screw head
Counterbore_Diameter = 11.1125;

// Plate thickness left under the screw head
Screw_Seat_Thickness = 5;

/* [Preview] */
// Draw dimension callouts on the plate and layout parts
Show_Dimensions = false;

/* [Hidden] */
$fn = 128;

EPSILON = 0.01;
JIG_MARGIN = 12;
SLOT_WIDTH = 1.6;
SLOT_LENGTH = 25;
// Keeps a burr on the plate corner from holding the lips off the edges
CORNER_RELIEF = 3;
COUNTERSINK_ANGLE = 82;
COUNTERSINK_DIAMETER = 13.5;
DRAWING_THICKNESS = 0.001;
STOCK_COLOR = "BurlyWood";
PRINT_COLOR = "DodgerBlue";

// Footprints of the router base and of the handle, which must not overlap
BASE_DIAMETER = 152;
HANDLE_DIAMETER = 32;

// Stand-ins for the assembly view, not measured parts
BASE_HEIGHT = 75;
MOTOR_DIAMETER = 90;
MOTOR_HEIGHT = 200;
GRIP_DIAMETER = 45;
BIT_DIAMETER = 19.05;
HANDLE_HEIGHT = 90;
PANEL_THICKNESS = 19;
PANEL_MARGIN = 50;
BANDING_THICKNESS = 6;
BANDING_PROUD = 1;

front = -Bit_Distance;
tail = Plate_Length - Bit_Distance;
half_width = Plate_Width / 2;
counterbore_radius = Counterbore_Diameter / 2;
seat_floor = Plate_Thickness - Screw_Seat_Thickness;
countersink_depth = (COUNTERSINK_DIAMETER - Handle_Bolt_Diameter) / 2 / tan(COUNTERSINK_ANGLE / 2);
screw_positions = [for (i = [0:3]) Screw_Circle_Diameter / 2 * [cos(Screw_Angle + 90 * i), sin(Screw_Angle + 90 * i)]];
screw_ys = [for (p = screw_positions) p.y];
farthest_screw_x = max([for (p = screw_positions) abs(p.x)]);
jig_rear = max(max(screw_ys), Shoulder_Distance) + JIG_MARGIN;
slot_x = half_width - JIG_MARGIN - SLOT_LENGTH / 2;

assert(Part == "jig" || Part == "plate" || Part == "layout" || Part == "assembly", "Part must be jig, plate, layout or assembly");
assert(Shoulder_Distance > front && Shoulder_Distance < tail, "Shoulder_Distance must lie on the plate");
assert(Bit_Hole_Diameter / 2 < min(Shoulder_Distance, Bit_Distance), "Bit_Hole_Diameter must stay inside the relief");
assert(Relief_Depth + Screw_Seat_Thickness < Plate_Thickness, "Relief_Depth and Screw_Seat_Thickness leave no counterbore in the relief");
assert(Screw_Hole_Diameter < Counterbore_Diameter, "Screw_Hole_Diameter must be less than Counterbore_Diameter");
assert(
  farthest_screw_x + counterbore_radius <= half_width && min(screw_ys) - counterbore_radius >= front && max(screw_ys) + counterbore_radius <= tail,
  "Counterbores must lie inside the plate: reduce Screw_Circle_Diameter"
);
assert(
  min([for (y = screw_ys) abs(y - Shoulder_Distance)]) >= counterbore_radius,
  "A counterbore straddles the shoulder: change Screw_Angle or Shoulder_Distance"
);
assert(Screw_Circle_Diameter / 2 - counterbore_radius > Bit_Hole_Diameter / 2, "Counterbores must clear the bit hole");
assert(
  Handle_Distance == 0 || (Handle_Distance - COUNTERSINK_DIAMETER / 2 >= Shoulder_Distance && Handle_Distance + HANDLE_DIAMETER / 2 <= tail),
  "Handle_Distance must lie between the shoulder and the tail end"
);
assert(Handle_Distance == 0 || Handle_Distance >= (BASE_DIAMETER + HANDLE_DIAMETER) / 2, "Handle_Distance must put the handle behind the router base");
assert(
  Handle_Distance == 0 || min([for (p = screw_positions) norm(p - [0, Handle_Distance])]) >= counterbore_radius + COUNTERSINK_DIAMETER / 2,
  "The handle hole must clear the screw counterbores"
);

function Mm(value) = str(round(value * 10) / 10);

module PlateOutline() {
  translate([-half_width, front]) square([Plate_Width, Plate_Length]);
}

module Blank() {
  linear_extrude(Plate_Thickness) PlateOutline();
}

module Relief() {
  translate([-half_width - EPSILON, front - EPSILON, -EPSILON])
    cube([Plate_Width + 2 * EPSILON, Shoulder_Distance - front + EPSILON, Relief_Depth + EPSILON]);
}

module ThroughHole(diameter) {
  translate([0, 0, -EPSILON]) cylinder(d = diameter, h = Plate_Thickness + 2 * EPSILON);
}

module ScrewHole() {
  ThroughHole(Screw_Hole_Diameter);
  translate([0, 0, -EPSILON]) cylinder(d = Counterbore_Diameter, h = seat_floor + EPSILON);
}

module HandleHole() {
  ThroughHole(Handle_Bolt_Diameter);
  translate([0, 0, -EPSILON]) cylinder(d1 = COUNTERSINK_DIAMETER, d2 = Handle_Bolt_Diameter, h = countersink_depth + EPSILON);
}

module Plate() {
  difference() {
    linear_extrude(Plate_Thickness) offset(r = Corner_Radius) offset(delta = -Corner_Radius) PlateOutline();
    Relief();
    ThroughHole(Bit_Hole_Diameter);
    for (p = screw_positions) translate(p) ScrewHole();
    if (Handle_Distance > 0) translate([0, Handle_Distance]) HandleHole();
  }
}

module JigFootprint() {
  translate([-half_width - Lip_Width, front - Lip_Width]) square([Plate_Width + Lip_Width, jig_rear - front + Lip_Width]);
}

module JigMarks() {
  for (p = concat(screw_positions, [[0, 0]])) translate(p) circle(d = Marking_Hole_Diameter);
  for (x = [-slot_x, slot_x]) translate([x, Shoulder_Distance]) square([SLOT_LENGTH, SLOT_WIDTH], center = true);
}

module JigLips() {
  translate([0, 0, Jig_Thickness - EPSILON]) linear_extrude(Lip_Height + EPSILON) difference() {
    JigFootprint();
    translate([-half_width, front]) square([Plate_Width + EPSILON, jig_rear - front + EPSILON]);
    translate([-half_width, front]) circle(d = CORNER_RELIEF);
  }
}

module Jig() {
  linear_extrude(Jig_Thickness) difference() {
    JigFootprint();
    JigMarks();
  }
  JigLips();
}

module Label(string, halign = "center") {
  text(string, size = $label_size, halign = halign, valign = "center");
}

module Line(from, to) {
  hull() for (p = [from, to]) translate(p) circle(d = $label_size / 10, $fn = 8);
}

module Ring(diameter) {
  difference() {
    circle(d = diameter + $label_size / 10);
    circle(d = diameter - $label_size / 10);
  }
}

// Dimension from u1 to u2 drawn at height v, with witness lines from v0
module SpanU(u1, u2, v0, v, label) {
  away = sign(v - v0) * $label_size;
  Line([u1, v], [u2, v]);
  for (u = [u1, u2]) Line([u, v0], [u, v + away / 3]);
  translate([(u1 + u2) / 2, v + away]) Label(label);
}

// Dimension from v1 to v2 drawn at position u, with witness lines from u0
module SpanV(v1, v2, u0, u, label) {
  away = sign(u - u0) * $label_size;
  Line([u, v1], [u, v2]);
  for (v = [v1, v2]) Line([u0, v], [u + away / 3, v]);
  translate([u + away / 2, (v1 + v2) / 2]) Label(label, halign = away > 0 ? "left" : "right");
}

// Drawings are laid out with u along the plate's length (Y) and v across it
module PlateBottomNotes() {
  first = screw_positions[0];
  translate([(front - Bit_Hole_Diameter / 2) / 2, 0]) Label(str("Relief ", Mm(Relief_Depth), " deep"));
  translate([(Shoulder_Distance + tail) / 2, -half_width / 2]) Label("Reference surface");
  translate([0, -Bit_Hole_Diameter / 2 - 1.5 * $label_size]) Label(str("dia ", Mm(Bit_Hole_Diameter)));
  translate([first.y + Counterbore_Diameter, first.x])
    Label(str("4x dia ", Mm(Screw_Hole_Diameter), ", counterbore dia ", Mm(Counterbore_Diameter), " to leave ", Mm(Screw_Seat_Thickness)), halign = "left");
  translate([tail - 2 * $label_size, half_width - 2 * $label_size]) Label(str("4x R", Mm(Corner_Radius)), halign = "right");
  if (Handle_Distance > 0) {
    translate([Handle_Distance, 0]) Ring(COUNTERSINK_DIAMETER);
    translate([Handle_Distance - COUNTERSINK_DIAMETER, 0]) Label(str("dia ", Mm(Handle_Bolt_Diameter), ", countersunk"), halign = "right");
  }
}

module PlateBottomDrawing() {
  step = 2.4 * $label_size;
  Line([Shoulder_Distance, -half_width], [Shoulder_Distance, half_width]);
  for (p = screw_positions) translate([p.y, p.x]) Ring(Counterbore_Diameter);
  SpanU(front, tail, -half_width, -half_width - step, Mm(Plate_Length));
  SpanV(-half_width, half_width, tail, tail + step, Mm(Plate_Width));
  SpanU(front, 0, half_width, half_width + step, Mm(Bit_Distance));
  SpanU(front, Shoulder_Distance, half_width, half_width + 2 * step, Mm(Shoulder_Distance - front));
  if (Handle_Distance > 0) SpanU(front, Handle_Distance, half_width, half_width + 3 * step, Mm(Handle_Distance - front));
  PlateBottomNotes();
}

// Hidden outline of one screw hole and its counterbore, seen from the side
module ScrewSection(y) {
  mouth = y < Shoulder_Distance ? Relief_Depth : 0;
  for (side = [-1, 1]) {
    Line([y + side * Screw_Hole_Diameter / 2, seat_floor], [y + side * Screw_Hole_Diameter / 2, Plate_Thickness]);
    Line([y + side * counterbore_radius, mouth], [y + side * counterbore_radius, seat_floor]);
  }
  Line([y - counterbore_radius, seat_floor], [y + counterbore_radius, seat_floor]);
}

module PlateSideDrawing() {
  step = 2 * $label_size;
  near = min(screw_ys) - counterbore_radius;
  far = max(screw_ys) + counterbore_radius;
  for (y = screw_ys) ScrewSection(y);
  for (side = [-1, 1]) Line([side * Bit_Hole_Diameter / 2, Relief_Depth], [side * Bit_Hole_Diameter / 2, Plate_Thickness]);
  SpanV(0, Relief_Depth, front, front - step, Mm(Relief_Depth));
  SpanV(Relief_Depth, seat_floor, near, near - step, Mm(seat_floor - Relief_Depth));
  SpanV(0, seat_floor, far, far + step, Mm(seat_floor));
  SpanV(seat_floor, Plate_Thickness, far, far + step, Mm(Screw_Seat_Thickness));
  SpanV(0, Plate_Thickness, far + 3 * step, far + 4 * step, Mm(Plate_Thickness));
  SpanU(front, Shoulder_Distance, 0, -step, Mm(Shoulder_Distance - front));
}

module PlateCallouts() {
  color("Black") {
    translate([0, 0, -1]) mirror([1, -1, 0]) linear_extrude(DRAWING_THICKNESS) PlateBottomDrawing($label_size = 6);
    translate([half_width + 1, 0, 0]) rotate([90, 0, 90]) linear_extrude(DRAWING_THICKNESS) PlateSideDrawing($label_size = 3);
  }
}

module PlateView() {
  color(STOCK_COLOR) Plate();
  if (Show_Dimensions) PlateCallouts();
}

module LayoutDrawing() {
  step = 2.4 * $label_size;
  edge = half_width + Lip_Width;
  SpanU(front, tail, -edge, -edge - step, Mm(Plate_Length));
  SpanV(-half_width, half_width, tail, tail + step, Mm(Plate_Width));
  translate([(jig_rear + tail) / 2, 0]) Label("Reference face up");
  translate([front - Lip_Width - $label_size, 0]) rotate(90) Label("Front end");
  translate([$label_size, 0]) Label("Bit axis", halign = "left");
  translate([Shoulder_Distance - $label_size, half_width - JIG_MARGIN - $label_size]) Label("Shoulder line", halign = "right");
  translate([min(screw_ys) + $label_size, farthest_screw_x]) Label("4x screw", halign = "left");
}

// The blank lies reference face up with the jig hooked over its front end and one side
module Layout() {
  rotate([0, 180, 0]) {
    color(STOCK_COLOR) Blank();
    color(PRINT_COLOR) translate([0, 0, -Jig_Thickness]) Jig();
  }
  if (Show_Dimensions) color("Black") translate([0, 0, Jig_Thickness + 1]) rotate(90) linear_extrude(DRAWING_THICKNESS) LayoutDrawing($label_size = 6);
}

module RouterStandIn() {
  color("Gold") difference() {
    cylinder(d = BASE_DIAMETER, h = BASE_HEIGHT);
    translate([0, 0, -EPSILON]) cylinder(d = MOTOR_DIAMETER, h = BASE_HEIGHT + 2 * EPSILON);
  }
  color("DimGray") {
    translate([0, 0, BASE_HEIGHT / 3]) cylinder(d = MOTOR_DIAMETER, h = MOTOR_HEIGHT);
    for (side = [-1, 1]) translate([side * (BASE_DIAMETER + GRIP_DIAMETER) / 2, 0, BASE_HEIGHT / 2]) sphere(d = GRIP_DIAMETER);
  }
  color("Silver") translate([0, 0, -Plate_Thickness]) cylinder(d = BIT_DIAMETER, h = Plate_Thickness + BASE_HEIGHT / 3);
}

// A panel under the reference surface, its edge banding trimmed flush on one side of the bit and still proud on the other
module PanelStandIn() {
  width = Plate_Width + 2 * PANEL_MARGIN;
  color("Wheat") translate([-width / 2, BANDING_THICKNESS / 2, -PANEL_THICKNESS])
    cube([width, tail + PANEL_MARGIN - BANDING_THICKNESS / 2, PANEL_THICKNESS]);
  color("SaddleBrown") translate([-width / 2, -BANDING_THICKNESS / 2, -PANEL_THICKNESS]) {
    cube([width / 2, BANDING_THICKNESS, PANEL_THICKNESS]);
    translate([width / 2, 0, 0]) cube([width / 2, BANDING_THICKNESS, PANEL_THICKNESS + BANDING_PROUD]);
  }
}

module Assembly() {
  color(STOCK_COLOR) Plate();
  translate([0, 0, Plate_Thickness]) RouterStandIn();
  if (Handle_Distance > 0) color(PRINT_COLOR) translate([0, Handle_Distance, Plate_Thickness]) cylinder(d = HANDLE_DIAMETER, h = HANDLE_HEIGHT);
  PanelStandIn();
}

if (Part == "jig") {
  Jig();
} else if (Part == "plate") {
  PlateView();
} else if (Part == "layout") {
  Layout();
} else {
  Assembly();
}
