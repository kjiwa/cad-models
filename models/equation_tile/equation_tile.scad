include <BOSL2/std.scad>
include <BOSL2/isosurface.scad>

/**
 * Square tile carrying the curve of an implicit equation, by default y sin(2x) = x cos(2y). The
 * figure is a line along the curve, or the area where the left side exceeds the right. It prints
 * as a relief tile, as a pocketed base with face-down inlay pieces, or as a field and figure for
 * a multi-material slicer. Neighboring windows join into a mosaic, locked by loose keys or by
 * tabs if wanted. All dimensions are in millimeters; the equation window is in radians.
 */

/* [Part] */
// Part to print
Part = "relief"; // [relief: Relief Tile, base: Inlay Base, inlay: Inlay Pieces, field: Multi-Color Field, figure: Multi-Color Figure, keys: Connector Keys]

/* [Equation] */
// Equation that shapes the figure
Equation = "stripes"; // [stripes: Stripes, rings: Rings, chladni: Chladni]

// Exponent on x and y, stripes only
Power = 1;

// Frequency along x in stripes, first mode number in Chladni
X_Frequency = 2;

// Frequency along y in stripes, second mode number in Chladni
Y_Frequency = 2;

// Phase shift of the right side in degrees, stripes only
Phase = 0;

/* [Window] */
// Equation value of x at the tile center
Window_Center_X = 0;

// Equation value of y at the tile center
Window_Center_Y = 0;

// Equation units across the tile
Window_Span = 20;

/* [Tile] */
// Tile edge length
Tile_Size = 100;

// Overall tile thickness
Thickness = 4;

// Height of the figure above the field, and depth of the inlay
Figure_Depth = 1.6;

// A line along the curve, or the region on one side of it, which the inlay parts need
Style = "line"; // [line: Line, region: Region]

// Width of the line in the Line style
Line_Width = 1.2;

/* [Fit] */
// Narrowest figure or field feature kept
Min_Feature = 1.2;

// Gap per side between an inlay piece and its pocket
Inlay_Clearance = 0.1;

// Distance between curve samples, smaller is smoother and slower
Curve_Resolution = 1;

/* [Connectors] */
// How neighboring tiles lock together
Connector = "none"; // [none: None, keys: Loose Keys, tabs: Jigsaw Tabs]

// Connectors on each tile edge
Connector_Count = 2; // [1:1:6]

// Length of a key across the seam, twice the reach of a tab
Connector_Length = 16;

// Width of a connector lobe
Connector_Width = 6;

// Gap per side between a key or tab and its pocket
Connector_Clearance = 0.15;

/* [Hidden] */
$fn = 32;

join = 0.01;
slab_height = Thickness - Figure_Depth;
// Half of the slab, so a pocket in the underside leaves the top face whole.
pocket_depth = slab_height / 2;
// Thinner than the pocket is deep, so a sagging pocket ceiling cannot lift the tile off its key.
key_thickness = pocket_depth - 0.2;
// The bed layer of a pocket is this much wider and taller, for the elephant's foot on both parts.
foot_relief = 0.3;
lobe_inset = (Connector_Length - Connector_Width) / 2;
edge_pitch = Tile_Size / Connector_Count;
edge_positions = [for (i = [0:Connector_Count - 1]) (i + 0.5) * edge_pitch - Tile_Size / 2];
pocket_edges = Connector == "keys" ? [0, 90, 180, 270] : Connector == "tabs" ? [180, 270] : [];
tab_edges = Connector == "tabs" ? [0, 90] : [];
has_slab = Part == "relief" || Part == "base" || Part == "field";
connectors_used = (Connector != "none" && has_slab) || Part == "keys";
mm_per_unit = Tile_Size / Window_Span;
// Traced past the tile edge so the cleanup and the line stroke never see the trace boundary.
trace_margin = 2 * Min_Feature + Line_Width;
// Short of half so a line exactly Min_Feature wide survives the opening.
cleanup_radius = Min_Feature / 2 - join;
// A line that the tile edge cuts lengthwise keeps a half or more: the neighboring tile carries the rest.
edge_radius = Style == "line" ? min(cleanup_radius, Line_Width / 4 - join) : cleanup_radius;

assert(Tile_Size > 0, "Tile_Size must be positive");
assert(Power > 0, "Power must be positive");
assert(Min_Feature > 2 * join, "Min_Feature must exceed 0.02");
assert(Figure_Depth > 0 && Figure_Depth < Thickness, "Figure_Depth must be positive and less than Thickness");
assert(Inlay_Clearance >= 0, "Inlay_Clearance must not be negative");
assert(Window_Span > 0, "Window_Span must be positive");
assert(Curve_Resolution > 0, "Curve_Resolution must be positive");
assert(
  !connectors_used || key_thickness > 0,
  "Thickness - Figure_Depth must exceed 0.4 to leave room for connectors"
);
assert(
  !connectors_used || lobe_inset - Connector_Width / 2 > Connector_Clearance,
  "Connector_Length / 2 - Connector_Width must exceed Connector_Clearance, or a pocket breaks the tile edge"
);
assert(
  !connectors_used
  || edge_pitch / 2 - Connector_Width / 2 > Connector_Length / 2 + 2 * Connector_Clearance,
  "Connector_Count is too many for Tile_Size: connectors collide at the corners"
);
assert(!connectors_used || Connector_Clearance >= 0, "Connector_Clearance must not be negative");
assert(Style != "line" || Line_Width >= Min_Feature, "Line_Width must be at least Min_Feature in the Line style");

function degrees(radians) = radians * 180 / PI;

function signed_power(v) = sign(v) * pow(abs(v), Power);

function stripes(x, y) =
  signed_power(y) * sin(degrees(X_Frequency * x))
  - signed_power(x) * cos(degrees(Y_Frequency * y) - Phase);

function rings(x, y) = sin(degrees(x * x + y * y)) - cos(degrees(x * y));

function chladni(x, y) =
  cos(degrees(X_Frequency * x)) * cos(degrees(Y_Frequency * y))
  + cos(degrees(Y_Frequency * x)) * cos(degrees(X_Frequency * y));

function traced_region(half = Window_Span / 2 + trace_margin / mm_per_unit) =
  contour(
    f = Equation == "rings" ? function(x, y) rings(x, y)
      : Equation == "chladni" ? function(x, y) chladni(x, y)
      : function(x, y) stripes(x, y),
    isovalue = [0, INF],
    bounding_box = [
      [Window_Center_X - half, Window_Center_Y - half],
      [Window_Center_X + half, Window_Center_Y + half],
    ],
    pixel_size = Curve_Resolution / mm_per_unit,
    exact_bounds = true
  );

// A variable so that the Line style, which draws the region twice, traces it once.
curve_region = traced_region();

module RawFigure() {
  if (len(curve_region) > 0)
    scale(mm_per_unit) translate([-Window_Center_X, -Window_Center_Y]) region(curve_region);
}

module StyledFigure() {
  if (Style == "line")
    difference() {
      offset(delta = Line_Width / 2) RawFigure();
      offset(delta = -Line_Width / 2) RawFigure();
    }
  else
    RawFigure();
}

// Chamfered, because a round offset doubles the vertices of every smooth outline it moves.
module Shift(distance) {
  offset(delta = distance, chamfer = true) children();
}

module CleanFigure() {
  Shift(-cleanup_radius) Shift(2 * cleanup_radius) Shift(-cleanup_radius) StyledFigure();
}

module TileOutline() {
  square(Tile_Size, center = true);
}

// Drops what is narrower than Min_Feature. An opening would also cut the corners on the tile edge.
module KeepWide(radius = cleanup_radius) {
  intersection() {
    children();
    Shift(2 * radius) Shift(-radius) children();
  }
}

module ClippedFigure() {
  intersection() {
    CleanFigure();
    TileOutline();
  }
}

module ClippedField() {
  difference() {
    TileOutline();
    KeepWide(edge_radius) ClippedFigure();
  }
}

// The clip leaves slivers of figure and of field along the tile edge. The last three offsets clear
// the zero-width strips that KeepWide leaves beside what it keeps.
module Figure() {
  Shift(-join) Shift(2 * join) Shift(-join)
    difference() {
      TileOutline();
      KeepWide() ClippedField();
    }
}

module Slab(height) {
  cuboid([Tile_Size, Tile_Size, height], anchor = BOTTOM);
}

module RaisedFigure() {
  up(Thickness - Figure_Depth) linear_extrude(Figure_Depth) Figure();
}

module Relief() {
  Slab(slab_height);
  RaisedFigure();
}

module PocketedSlab(clearance) {
  difference() {
    Slab(Thickness);
    up(Thickness - Figure_Depth)
      linear_extrude(Figure_Depth + join) Shift(clearance) Figure();
  }
}

// Mirrored because the pieces print face down.
module Inlay() {
  linear_extrude(Figure_Depth) xflip() Figure();
}

// Two lobes and a neck, lying across the seam at the origin.
module ConnectorOutline(grow = 0) {
  offset(r = grow) {
    xcopies(2 * lobe_inset) circle(d = Connector_Width);
    square([2 * lobe_inset, Connector_Width / 2], center = true);
  }
}

module AtEdges(edges) {
  for (angle = edges, position = edge_positions)
    zrot(angle) translate([Tile_Size / 2, position]) children();
}

module Pockets() {
  AtEdges(pocket_edges) {
    down(join) linear_extrude(pocket_depth + join) ConnectorOutline(Connector_Clearance);
    down(join) linear_extrude(foot_relief + join) ConnectorOutline(Connector_Clearance + foot_relief);
  }
}

module Tabs() {
  AtEdges(tab_edges) linear_extrude(key_thickness) ConnectorOutline();
}

module Connected() {
  difference() {
    union() {
      children();
      Tabs();
    }
    Pockets();
  }
}

module Keys() {
  ycopies(2 * Connector_Width, n = 2 * Connector_Count)
    linear_extrude(key_thickness) ConnectorOutline();
}

if (Part == "base") Connected() PocketedSlab(Inlay_Clearance);
else if (Part == "inlay") Inlay();
else if (Part == "field") Connected() PocketedSlab(0);
else if (Part == "figure") RaisedFigure();
else if (Part == "keys") Keys();
else Connected() Relief();
