include <BOSL2/std.scad>
include <flower_garden/flower_garden.scad>

/**
 * Screw-held peg and glued socket bushing for the Doloowee Flower Garden set. The peg repairs a
 * snapped stem, or with no collar screws to a wooden part. The screw head sits on the peg tip
 * and forms the end of the peg. The socket glues into a hole drilled in wood. Print as modeled,
 * without supports. All dimensions are in millimeters.
 */

/* [Part] */
// Part to print
Part = "peg"; // [peg: Peg, socket: Socket]

/* [Peg] */
// Diametral fit added to the peg, larger for tighter
Peg_Fit = 0;

// Depth of the collar that grips the stem (0 to disable)
Collar_Depth = 8;

// Diametral fit added to the collar bore, larger for looser
Collar_Fit = 0.2;

// Diameter the stem gains from the seat to the collar rim
Collar_Flare = 1;

// Diameter of the shoulder disc and collar
Shoulder_Diameter = 13;

// Thickness of the shoulder disc
Shoulder_Thickness = 1.6;

/* [Screw] */
// Screw thread diameter (3.5 for a #6 screw)
Screw_Diameter = 3.5;

// Screw length under the head (19.05 for 3/4 in)
Screw_Length = 19.05;

// Depth the screw enters the stem or wood
Screw_Engagement = 8.5;

// Screw head diameter, measured on the screw used
Screw_Head_Diameter = 7;

// Screw head height, measured on the screw used
Screw_Head_Height = 2.4;

/* [Socket] */
// Bushing outer diameter (12.7 for a 1/2 in drilled hole)
Bushing_Diameter = 12.7;

// Diametral fit added to the socket bore, larger for looser
Socket_Fit = 0;

// Diameter of the flange at the socket mouth
Flange_Diameter = 16;

// Thickness of the flange at the socket mouth
Flange_Thickness = 1.2;

/* [Hidden] */
$fn = 64;

screw_clearance = 0.4;
glue_clearance = 0.2;
// One layer left across the screw hole so the stem seat prints as a plain bridge; the screw pierces it
bridge_skin = 0.2;
edge_rounding = 0.6;
entry_chamfer = 0.5;
min_peg_length = 6;
min_wall = 1.2;
min_core_wall = 1;
floor_thickness = 1;
join = 0.01;

peg_length = Screw_Length - Screw_Engagement - Shoulder_Thickness;
screw_hole = Screw_Diameter + screw_clearance;
collar_bore = STEM_DIAMETER + Collar_Fit;
bushing = Bushing_Diameter - glue_clearance;
mouth = SOCKET_MOUTH_DIAMETER + Socket_Fit;

module Check_Peg() {
  assert(Screw_Engagement >= 2 * Screw_Diameter, "Screw_Engagement must be at least 2 x Screw_Diameter");
  assert(peg_length >= min_peg_length, "Screw_Length is too short: the printed peg would be under 6");
  assert(peg_length + Screw_Head_Height <= PEG_LENGTH, "Peg and screw head must fit within the 13 nominal peg length");
  assert(Screw_Head_Diameter < fg_peg_diameter(peg_length, Peg_Fit), "Screw_Head_Diameter must be smaller than the peg tip");
  assert((fg_peg_diameter(peg_length, Peg_Fit) - 2 * PEG_RIB_HEIGHT - screw_hole) / 2 >= min_core_wall, "Screw_Diameter is too large: the peg core wall would be under 1");
  assert(Shoulder_Thickness >= edge_rounding, "Shoulder_Thickness must be at least the edge rounding");
  assert(Shoulder_Diameter >= PEG_SHOULDER_DIAMETER + 2 * edge_rounding, "Shoulder_Diameter is too small for the peg");
  assert(Collar_Flare >= 0, "Collar_Flare must not be negative");
  assert(Collar_Depth == 0 || Shoulder_Diameter - collar_bore - Collar_Flare >= 4 * edge_rounding, "Collar wall is too thin: raise Shoulder_Diameter");
  assert(Collar_Depth == 0 || Collar_Depth >= 2 * edge_rounding, "Collar_Depth must be 0 or at least twice the edge rounding");
}

module Check_Socket() {
  assert((bushing - mouth) / 2 >= min_wall, "Bushing_Diameter leaves too thin a wall at the socket mouth");
  assert(Flange_Diameter > bushing, "Flange_Diameter must exceed the bushing diameter");
  assert(Flange_Thickness >= edge_rounding && Flange_Thickness < SOCKET_DEPTH, "Flange_Thickness is out of range");
}

module Collar() {
  if (Collar_Depth > 0)
    tube(h = Collar_Depth, od = Shoulder_Diameter, id1 = collar_bore + Collar_Flare, id2 = collar_bore, rounding1 = edge_rounding, anchor = BOTTOM);
}

module Peg_Body() {
  Collar();
  up(Collar_Depth) {
    cyl(d = Shoulder_Diameter, h = Shoulder_Thickness, rounding2 = edge_rounding, anchor = BOTTOM);
    up(Shoulder_Thickness) fg_peg(length = peg_length, fit = Peg_Fit);
  }
}

// Collar rim on the bed, peg up
module Peg() {
  Check_Peg();
  skin = Collar_Depth > 0 ? bridge_skin : -join;
  difference() {
    Peg_Body();
    up(Collar_Depth + skin) cyl(d = screw_hole, h = Shoulder_Thickness + peg_length - skin + join, anchor = BOTTOM);
  }
}

// Flange and socket mouth on the bed; the floor keeps glue out of the bore
module Socket() {
  Check_Socket();
  difference() {
    union() {
      cyl(d = Flange_Diameter, h = Flange_Thickness, rounding1 = edge_rounding, anchor = BOTTOM);
      cyl(d = bushing, h = SOCKET_DEPTH + floor_thickness, chamfer2 = entry_chamfer, anchor = BOTTOM);
    }
    fg_socket(fit = Socket_Fit, depth = SOCKET_DEPTH - SOCKET_OVERCUT);
  }
}

if (Part == "socket") Socket();
else Peg();
