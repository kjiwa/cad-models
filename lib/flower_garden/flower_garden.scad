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

// Diameter lost per unit of length, shared by peg and socket
PEG_TAPER = (PEG_SHOULDER_DIAMETER - PEG_TIP_DIAMETER) / PEG_LENGTH;

// Printed geometry: the core is thicker than the molded one so the peg survives bending
PEG_RIB_HEIGHT = 1;
PEG_RIB_WIDTH = 2.5;
PEG_ROOT_FILLET = 1;
PEG_TIP_ROUNDING = 0.5;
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

// Cutter. Datum: mouth plane at z = 0, axis on Z, floor toward +Z. Cuts slightly past both ends.
module fg_socket(fit = 0, depth = SOCKET_DEPTH) {
  e = SOCKET_OVERCUT;
  c = SOCKET_MOUTH_CHAMFER;
  down(e) cyl(d1 = fg_socket_diameter(-e, fit), d2 = fg_socket_diameter(depth + e, fit), h = depth + 2 * e, anchor = BOTTOM);
  down(e) cyl(d1 = fg_socket_diameter(c, fit) + 2 * (c + e), d2 = fg_socket_diameter(c, fit), h = c + e, anchor = BOTTOM);
}

// Datum: foot at z = 0, axis on Z. The fillet spreads onto whatever the foot stands on.
module fg_stem(length) {
  cyl(d = STEM_DIAMETER, h = length, rounding1 = -STEM_ROOT_FILLET, anchor = BOTTOM);
}
