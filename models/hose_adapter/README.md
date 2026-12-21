# Hose Adapter

A 3D-printable adapter connecting tool dust extraction ports to vacuum hoses. The defaults and presets fit
Makita vacuums and dust extractors.

## Features

- Each end plugs inside its port or sockets over it, with a taper that follows a tapered port or cuff.
- Sockets have a lead-in chamfer and a stop ring, so the port cannot slide into the middle of the adapter.
- Tapered transition between the two diameters, printable without supports.
- Configurable port diameters, section lengths, and wall thickness.

<!-- BEGIN GENERATED -->

## Parameters

### Tool Port

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Tool_Port_Fit` | `"inside"` | Plug Inside, Socket Over | How the tool end mates with the port |
| `Tool_Port_Diameter` | `34.5` |  | Port diameter at its end, inside for a plug or outside for a socket (the default fits the DeWalt DW618) |
| `Tool_Port_Base_Diameter` | `0` |  | Port diameter farther from its end, for a tapered port (0 = auto) |
| `Tool_Port_Base_Distance` | `20` |  | Distance from the port end to where the base diameter was measured |

### Vacuum Port

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Vacuum_Port_Fit` | `"inside"` | Plug Inside, Socket Over | How the vacuum end mates with the hose |
| `Vacuum_Port_Diameter` | `37` |  | Hose diameter at its end, inside for a plug or outside for a socket (the default fits a Makita hose) |
| `Vacuum_Port_Base_Diameter` | `0` |  | Hose diameter farther from its end, for a tapered cuff (0 = auto) |
| `Vacuum_Port_Base_Distance` | `20` |  | Distance from the hose end to where the base diameter was measured |

### Adapter

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Wall_Thickness` | `2` |  | Wall thickness of the adapter shell |
| `End_Length` | `20` |  | Length of each end section, which is the plug length or socket depth |
| `Taper_Length` | `10` |  | Length of the tapered middle section |

## Presets

- `Makita_XJP03`
- `Ryobi_P411`
- `Kreg_K4`

<!-- END GENERATED -->

## Printing

- **Material**: PETG or ABS/ASA for impact and abrasion resistance.
- **Orientation**: Upright on either end section, no supports required.
- **Socket fit**: Sockets have no added clearance. A tapered port wedges into its socket, short of the stop ring
  if the print comes out tight. A straight socket cannot wedge, so add about 0.3 mm to its port diameter.
- **Walls**: 3 to 4 perimeters for solid walls without infill gaps.
- **Layer Height**: 0.20 mm or 0.28 mm.

## Tool Port Diameters

- Makita XJP03 plate joiner: socket over a port of `30.65` mm outside diameter at its end and `31.5` mm at
  21 mm, to a Makita XCV11 hose cuff of `44.2` mm at its end and `45.3` mm at 41 mm (`Makita_XJP03`)
- DeWalt DW618 router plunge base: `34.5` mm (the default)
- Ryobi P411 cordless random orbit sander: `31.5` mm (`Ryobi_P411`)
- Kreg pocket hole jig K4: `30.5` mm (`Kreg_K4`)
