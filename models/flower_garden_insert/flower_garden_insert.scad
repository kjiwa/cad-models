include <BOSL2/std.scad>
include <flower_garden/flower_garden.scad>

/**
 * Screw-held peg, socket plug and glued socket bushing for the Doloowee Flower Garden set. The peg
 * repairs a snapped stem, or with no collar mounts on a wooden part. Its screw comes from the other
 * side, down the stem's socket or through the wood, and threads into a pilot hole in the peg. The
 * plug wedges in a socket that lost its floor and holds a heat-set insert; the screw then passes
 * through the peg and its head forms the tip. The socket glues into a hole drilled in wood.
 * Print as modeled, without supports. All dimensions are in millimeters.
 */

/* [Part] */
// Part to print
Part = "peg"; // [peg: Peg, plug: Plug, socket: Socket]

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
// Screw thread diameter (2.9 for a #4 screw, 3 for M3)
Screw_Diameter = 2.9;

// Length of screw that sticks out of the stem end or the wood, measured with the screw in place
Screw_Protrusion = 10.5;

// Height of a screw head that forms the peg tip, for a screw driven from the tip (0 to disable)
Screw_Head_Height = 0;

/* [Plug] */
// Socket diameter where the wide end of the plug stops
Plug_Wide_Diameter = 7.95;

// Socket diameter at the narrow end of the plug
Plug_Narrow_Diameter = 7.4;

// Length of the plug
Plug_Length = 9;

// Diametral fit added to the plug, larger to stop nearer the socket mouth
Plug_Fit = 0;

// Hole diameter for the heat-set insert pressed into the wide end
Insert_Diameter = 4;

// Length of the heat-set insert
Insert_Length = 5.7;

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

// Pilot hole as a share of the thread diameter, for a screw that forms its own thread
pilot_ratio = 0.85;
pilot_margin = 1;
screw_clearance = 0.2;
tip_wall = 1.2;
glue_clearance = 0.2;
// One layer left across the pilot hole so the stem seat prints as a plain bridge; the screw pierces it. A through
// hole takes two layers of this height to close over the collar bore
bridge_skin = 0.2;
edge_rounding = 0.6;
entry_chamfer = 0.5;
min_wall = 1.2;
min_core_wall = 1;
// A thinner wall bulges when the insert is set
min_insert_wall = 1.6;
min_ledge = 0.3;
floor_thickness = 1;
join = 0.01;

pilot = Screw_Diameter * pilot_ratio;
pilot_depth = Screw_Protrusion + pilot_margin;
clearance_hole = Screw_Diameter + screw_clearance;
peg_length = PEG_LENGTH - max(0, Screw_Head_Height);
collar_bore = STEM_DIAMETER + Collar_Fit;
plug_wide = Plug_Wide_Diameter + Plug_Fit;
plug_narrow = Plug_Narrow_Diameter + Plug_Fit;
bushing = Bushing_Diameter - glue_clearance;
mouth = SOCKET_MOUTH_DIAMETER + Socket_Fit;

module Check_Screw() {
  core = fg_peg_diameter(max(0, pilot_depth - Shoulder_Thickness), Peg_Fit) - 2 * PEG_RIB_HEIGHT;
  assert(Screw_Protrusion >= 2 * Screw_Diameter, "Screw_Protrusion must be at least 2 x Screw_Diameter for the thread to hold");
  assert(pilot_depth <= Shoulder_Thickness + PEG_LENGTH - tip_wall, "Screw_Protrusion is too long: the screw would reach the peg tip");
  assert((core - Screw_Diameter) / 2 >= min_core_wall, "Screw_Diameter is too large: the peg core wall would be under 1");
}

module Check_Through_Screw() {
  core = fg_peg_diameter(peg_length, Peg_Fit) - 2 * PEG_RIB_HEIGHT;
  assert(Screw_Head_Height <= PEG_LENGTH / 2, str("Screw_Head_Height must be at most ", PEG_LENGTH / 2));
  assert((core - clearance_hole) / 2 >= min_core_wall, "Screw_Diameter is too large: the peg core wall would be under 1");
}

module Check_Peg() {
  if (Screw_Head_Height > 0) Check_Through_Screw();
  else Check_Screw();
  assert(Shoulder_Thickness >= edge_rounding, "Shoulder_Thickness must be at least the edge rounding");
  assert(Shoulder_Diameter >= PEG_SHOULDER_DIAMETER + 2 * edge_rounding, "Shoulder_Diameter is too small for the peg");
  assert(Collar_Flare >= 0, "Collar_Flare must not be negative");
  assert(Collar_Depth == 0 || Shoulder_Diameter - collar_bore - Collar_Flare >= 4 * edge_rounding, "Collar wall is too thin: raise Shoulder_Diameter");
  assert(Collar_Depth == 0 || Collar_Depth >= 2 * edge_rounding, "Collar_Depth must be 0 or at least twice the edge rounding");
}

module Check_Plug() {
  assert(Plug_Length > entry_chamfer + edge_rounding, str("Plug_Length must be over ", entry_chamfer + edge_rounding));
  assert(Plug_Narrow_Diameter < Plug_Wide_Diameter, "Plug_Narrow_Diameter must be under Plug_Wide_Diameter");
  assert(plug_wide < SOCKET_MOUTH_DIAMETER, "Plug_Wide_Diameter is too large: the plug would not pass the socket mouth");
  assert((plug_narrow - clearance_hole) / 2 >= min_wall, str("Plug_Narrow_Diameter is too small: the wall around the screw hole would be under ", min_wall));
  pocket_end = plug_wide - (plug_wide - plug_narrow) * Insert_Length / Plug_Length;
  assert(Insert_Length > 0, "Insert_Length must be positive");
  assert((Insert_Diameter - clearance_hole) / 2 >= min_ledge, str("Insert_Diameter must be at least ", clearance_hole + 2 * min_ledge, " to leave a ledge around the screw clearance hole"));
  assert(Plug_Length - Insert_Length >= min_wall, str("Plug_Length is too short: the ledge under the insert would be under ", min_wall));
  assert((pocket_end - Insert_Diameter) / 2 >= min_insert_wall, str("The plug wall around the insert would be under ", min_insert_wall, ": lower Insert_Diameter or raise Plug_Fit"));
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

// Cutter. Datum: seat at z = 0. Stops short of the tip.
module Pilot_Hole() {
  skin = Collar_Depth > 0 ? bridge_skin : -join;
  up(skin) cyl(d = pilot, h = pilot_depth - skin, anchor = BOTTOM);
}

// Cutter. Datum: seat at z = 0, over the collar bore. Beside a slot, then across it, every bridge is a straight line
// anchored at both ends; a round hole in the first layer would start in mid air.
module Seat_Steps() {
  down(join) intersection() {
    cuboid([collar_bore, clearance_hole, bridge_skin + join], anchor = BOTTOM);
    cyl(d = collar_bore, h = bridge_skin + join, anchor = BOTTOM);
  }
  up(bridge_skin - join) cuboid([clearance_hole, clearance_hole, bridge_skin + join], anchor = BOTTOM);
}

// Cutter. Datum: seat at z = 0. Runs out through the tip.
module Through_Hole() {
  start = Collar_Depth > 0 ? 2 * bridge_skin : 0;
  if (Collar_Depth > 0) Seat_Steps();
  up(start - join) cyl(d = clearance_hole, h = Shoulder_Thickness + peg_length - start + 2 * join, anchor = BOTTOM);
}

// Collar rim on the bed, peg up
module Peg() {
  Check_Peg();
  difference() {
    Peg_Body();
    up(Collar_Depth)
      if (Screw_Head_Height > 0) Through_Hole();
      else Pilot_Hole();
  }
}

// Wide end on the bed, where the insert goes in: the screw pulls it against the ledge and the plug into the taper.
// The chamfer keeps elephant foot off the cone.
module Plug() {
  Check_Plug();
  difference() {
    cyl(d1 = plug_wide, d2 = plug_narrow, h = Plug_Length, chamfer1 = entry_chamfer, rounding2 = edge_rounding, anchor = BOTTOM);
    down(join) cyl(d = clearance_hole, h = Plug_Length + 2 * join, anchor = BOTTOM);
    down(join) cyl(d = Insert_Diameter, h = Insert_Length + join, anchor = BOTTOM);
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
else if (Part == "plug") Plug();
else Peg();
