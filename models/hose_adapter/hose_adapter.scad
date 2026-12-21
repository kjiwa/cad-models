/**
 * Hose adapter between a tool dust port and a vacuum hose. Each end either plugs
 * into its port or sockets over it, and can follow the port's taper. The tool end
 * sits at Z=0. All dimensions are in millimeters.
 */

/* [Tool Port] */
// How the tool end mates with the port
Tool_Port_Fit = "inside"; // [inside: Plug Inside, over: Socket Over]

// Port diameter at its end, inside for a plug or outside for a socket (the default fits the DeWalt DW618)
Tool_Port_Diameter = 34.5;

// Port diameter farther from its end, for a tapered port (0 = auto)
Tool_Port_Base_Diameter = 0;

// Distance from the port end to where the base diameter was measured
Tool_Port_Base_Distance = 20;

/* [Vacuum Port] */
// How the vacuum end mates with the hose
Vacuum_Port_Fit = "inside"; // [inside: Plug Inside, over: Socket Over]

// Hose diameter at its end, inside for a plug or outside for a socket (the default fits a Makita hose)
Vacuum_Port_Diameter = 37;

// Hose diameter farther from its end, for a tapered cuff (0 = auto)
Vacuum_Port_Base_Diameter = 0;

// Distance from the hose end to where the base diameter was measured
Vacuum_Port_Base_Distance = 20;

/* [Adapter] */
// Wall thickness of the adapter shell
Wall_Thickness = 2;

// Length of each end section, which is the plug length or socket depth
End_Length = 20;

// Length of the tapered middle section
Taper_Length = 10;

/* [Hidden] */
$fn = 64;

// [fit, diameter, base diameter, base distance]
tool_port = [Tool_Port_Fit, Tool_Port_Diameter, Tool_Port_Base_Diameter, Tool_Port_Base_Distance];
vacuum_port = [Vacuum_Port_Fit, Vacuum_Port_Diameter, Vacuum_Port_Base_Diameter, Vacuum_Port_Base_Distance];

// 45 degree chamfer easing a port into a socket
lead_in = min(0.5, Wall_Thickness / 2);

function is_over(port) = port[0] == "over";

// Diameter change per unit of distance from the port end
function port_slope(port) = port[2] == 0 ? 0 : (port[2] - port[1]) / port[3];

// Radius of the mating surface z above the adapter's end face; the port end reaches z = End_Length
function mating_radius(port, z) = (port[1] + port_slope(port) * (End_Length - z)) / 2;

// Height of the 45 degree ring that stops a port at the bottom of a socket
function stop_height(port) = is_over(port) ? Wall_Thickness : 0;

// [radius, z] points of one end, from its end face toward the middle
function outer_profile(port) =
  let (wall = is_over(port) ? Wall_Thickness : 0)
    [for (z = [0, End_Length]) [mating_radius(port, z) + wall, z]];

function bore_profile(port) =
  is_over(port) ?
    [
      [mating_radius(port, 0) + lead_in, 0],
      [mating_radius(port, lead_in), lead_in],
      [mating_radius(port, End_Length), End_Length],
      [mating_radius(port, End_Length) - Wall_Thickness, End_Length + stop_height(port)],
    ]
  : [for (z = [0, End_Length]) [mating_radius(port, z) - Wall_Thickness, z]];

function reversed(points) = [for (i = [len(points) - 1:-1:0]) points[i]];

// The same end seen from the other side of the adapter, running from the middle to the end face
function from_top(points, height) = [for (p = reversed(points)) [p.x, height - p.y]];

// Height over which the bore changes from one end's diameter to the other's
bore_taper_length = Taper_Length - stop_height(tool_port) - stop_height(vacuum_port);

assert(Wall_Thickness > 0, "Wall_Thickness must be positive");
assert(End_Length > lead_in, "End_Length is too short");
assert(Tool_Port_Base_Diameter == 0 || Tool_Port_Base_Distance > 0, "Tool_Port_Base_Distance must be positive");
assert(Vacuum_Port_Base_Diameter == 0 || Vacuum_Port_Base_Distance > 0, "Vacuum_Port_Base_Distance must be positive");
assert(!is_over(tool_port) || port_slope(tool_port) >= 0,
       "Tool_Port socket narrows toward its mouth, so raise Tool_Port_Base_Diameter");
assert(!is_over(vacuum_port) || port_slope(vacuum_port) >= 0,
       "Vacuum_Port socket narrows toward its mouth, so raise Vacuum_Port_Base_Diameter");
assert(abs(port_slope(tool_port)) <= 2, "Tool_Port taper is too steep to print without supports");
assert(abs(port_slope(vacuum_port)) <= 2, "Vacuum_Port taper is too steep to print without supports");
assert(!is_over(tool_port) || Tool_Port_Base_Diameter == 0 || End_Length <= Tool_Port_Base_Distance,
       "End_Length runs past Tool_Port_Base_Distance");
assert(!is_over(vacuum_port) || Vacuum_Port_Base_Diameter == 0 || End_Length <= Vacuum_Port_Base_Distance,
       "End_Length runs past Vacuum_Port_Base_Distance");
assert(2 * Wall_Thickness < 2 * min(mating_radius(tool_port, 0), mating_radius(tool_port, End_Length)),
       "Wall_Thickness must be less than half the tool port diameter");
assert(2 * Wall_Thickness < 2 * min(mating_radius(vacuum_port, 0), mating_radius(vacuum_port, End_Length)),
       "Wall_Thickness must be less than half the vacuum port diameter");
assert(bore_taper_length > 0, "Taper_Length is too short for the socket stops");
assert(abs(Vacuum_Port_Diameter - Tool_Port_Diameter) / 2 <= bore_taper_length,
       "Lengthen Taper_Length to keep the bore printable without supports");

module hose_adapter() {
  height = 2 * End_Length + Taper_Length;
  outer = concat(outer_profile(tool_port), from_top(outer_profile(vacuum_port), height));
  bore = concat(bore_profile(tool_port), from_top(bore_profile(vacuum_port), height));

  rotate_extrude() polygon(concat(outer, reversed(bore)));
}

hose_adapter();
