/**
 * Peg and socket interface of the Doloowee Flower Garden building set: a self-holding taper
 * with four ribs on the peg and a matching cone in the socket. All dimensions are in
 * millimeters; fit offsets are on diameter.
 */

include <BOSL2/std.scad>

// Measured from the set
PEG_SHOULDER_DIAMETER = 9;
PEG_TIP_DIAMETER = 8;
PEG_LENGTH = 13;
PEG_RIB_COUNT = 4;
STEM_DIAMETER = 9;
SOCKET_MOUTH_DIAMETER = 9;
STACK_PITCH = 25;
BASE_HOLE_PITCH = 30;

// Diameter lost per unit of length, shared by peg and socket
PEG_TAPER = (PEG_SHOULDER_DIAMETER - PEG_TIP_DIAMETER) / PEG_LENGTH;

// Printed geometry: the core is thicker than the molded one so the peg survives bending
PEG_RIB_HEIGHT = 1;
PEG_RIB_WIDTH = 2.5;
PEG_ROOT_FILLET = 1;
PEG_TIP_ROUNDING = 0.5;
PEG_LYING_SINK = 0.15;
STEM_ROOT_FILLET = 1;
SOCKET_DEPTH = PEG_LENGTH + 1;
SOCKET_MOUTH_CHAMFER = 0.5;
SOCKET_OVERCUT = 0.01;

// Peg envelope diameter at a distance from the shoulder plane
function fg_peg_diameter(distance, fit = 0) =
  PEG_SHOULDER_DIAMETER + fit - distance * PEG_TAPER;

// Bore diameter at a distance from the mouth plane
function fg_socket_diameter(distance, fit = 0) =
  SOCKET_MOUTH_DIAMETER + fit - distance * PEG_TAPER;

module fg_rib_slabs(length) {
  for (i = [0:PEG_RIB_COUNT / 2 - 1])
    rotate(i * 360 / PEG_RIB_COUNT)
      cuboid([PEG_SHOULDER_DIAMETER * 2, PEG_RIB_WIDTH, length], anchor = BOTTOM);
}

// Datum: shoulder plane at z = 0, axis on Z, tip toward +Z. Rib centers lie on the X and Y axes.
module fg_peg(length = PEG_LENGTH, fit = 0) {
  root = fg_peg_diameter(0, fit);
  tip = fg_peg_diameter(length, fit);
  core = 2 * PEG_RIB_HEIGHT;
  cyl(d1 = root - core, d2 = tip - core, h = length, rounding1 = -PEG_ROOT_FILLET, rounding2 = PEG_TIP_ROUNDING, anchor = BOTTOM);
  intersection() {
    cyl(d1 = root, d2 = tip, h = length, rounding2 = PEG_TIP_ROUNDING, anchor = BOTTOM);
    fg_rib_slabs(length);
  }
}

// Datum: bed at z = 0, standing on a face at y = 0 with the tip toward +Y. The axis drops toward the tip so both lower rib
// crests lie on the bed, and the root sinks behind the face so the tilted shoulder joins it all round.
module fg_lying_peg(length = PEG_LENGTH, fit = 0) {
  lower_rib = 45;
  root = fg_peg_diameter(0, fit);
  slope = atan(PEG_TAPER / 2 * cos(lower_rib));
  difference() {
    translate([0, -PEG_LYING_SINK, root / 2 * cos(lower_rib)])
      rotate([-slope, 0, 0]) rotate([-90, 0, 0]) rotate([0, 0, lower_rib]) fg_peg(length, fit);
    cuboid([2 * root, 3 * length, root], anchor = TOP);
  }
}

// Cutter. Datum: mouth plane at z = 0, axis on Z, floor toward +Z. Cuts slightly past both ends.
module fg_socket(fit = 0, depth = SOCKET_DEPTH) {
  e = SOCKET_OVERCUT;
  c = SOCKET_MOUTH_CHAMFER;
  down(e) cyl(d1 = fg_socket_diameter(-e, fit), d2 = fg_socket_diameter(depth + e, fit), h = depth + 2 * e, anchor = BOTTOM);
  down(e) cyl(d1 = fg_socket_diameter(c, fit) + 2 * (c + e), d2 = fg_socket_diameter(c, fit), h = c + e, anchor = BOTTOM);
}

// Datum: axis on Y from y_floor to y_mouth, round below and flat at one radius toward +Z.
module fg_bridged_cone(d_floor, d_mouth, y_floor, y_mouth) {
  translate([0, (y_floor + y_mouth) / 2, 0])
    teardrop(h = y_mouth - y_floor, d1 = d_floor, d2 = d_mouth, cap_h1 = d_floor / 2, cap_h2 = d_mouth / 2);
}

// Cutter for a bore printed parallel to the bed. Datum: mouth plane at y = 0, axis on Y, floor toward -Y, bed normal +Z. Cuts slightly past both ends.
module fg_lying_socket(fit = 0, depth = SOCKET_DEPTH) {
  e = SOCKET_OVERCUT;
  c = SOCKET_MOUTH_CHAMFER;
  fg_bridged_cone(fg_socket_diameter(depth + e, fit), fg_socket_diameter(-e, fit), -depth - e, e);
  fg_bridged_cone(fg_socket_diameter(c, fit), fg_socket_diameter(c, fit) + 2 * (c + e), -c, e);
}

// Body thickness that walls a lying socket inside rounded faces, with margin of flat land beside the mouth
function fg_lying_thickness(rounding, margin) =
  SOCKET_MOUTH_DIAMETER + 2 * (SOCKET_MOUTH_CHAMFER + rounding + margin);

// Datum: as fg_lying_peg. The lower edge rounding of the body behind the face would otherwise leave a notch under
// the root of the peg.
module fg_lying_peg_root(rounding) {
  cuboid([PEG_SHOULDER_DIAMETER, rounding, rounding], anchor = FRONT + BOTTOM);
}

// Datum: foot at z = 0, axis on Z. The fillet spreads onto whatever the foot stands on.
module fg_stem(length) {
  cyl(d = STEM_DIAMETER, h = length, rounding1 = -STEM_ROOT_FILLET, anchor = BOTTOM);
}
