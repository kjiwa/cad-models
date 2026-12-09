# Makita Router Base Plate

A 3D-printable replacement base plate for a Makita trim router (RT0700C, RT0701C, XTR01Z) with a wider bit opening, so a 1-1/4" bit passes where the stock 1-3/16" opening stops it.

## Features

- The bit axis is at the plate center and the flat edge sits `Flat_Distance` from it, as on the stock plate.
- Four M4 screw holes match the stock hole pattern. `Screw_Head_Style` seats flat heads in a 90 degree countersink, or pan, button and socket cap heads in a flat-floored counterbore.
- `Opening_Diameter` sets the bit opening; the build refuses an opening that comes within 1 mm of a screw head.
- Top and bottom outer edges are chamfered.

<!-- BEGIN GENERATED -->

## Parameters

### Plate

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Plate_Diameter` | `88.9` |  | Plate outside diameter |
| `Flat_Distance` | `39.25` |  | Distance from the bit axis to the flat edge (0 to disable) |
| `Plate_Thickness` | `6` |  | Plate thickness |
| `Edge_Chamfer` | `0.6` |  | Chamfer on the top and bottom outer edges (0 to disable) |

### Opening

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Opening_Diameter` | `37` |  | Diameter of the bit opening, at least the bit diameter plus 3 (37 clears the 36 opening in the router base) |

### Screw Holes

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Near_Screw_Spacing` | `54` |  | Distance between the two screws nearest the flat |
| `Near_Screw_Distance` | `19` |  | Distance from the bit axis to the two screws nearest the flat |
| `Far_Screw_Spacing` | `56` |  | Distance between the two screws farthest from the flat |
| `Far_Screw_Distance` | `26` |  | Distance from the bit axis to the two screws farthest from the flat |
| `Screw_Hole_Diameter` | `4.5` |  | Screw shank hole diameter |
| `Screw_Head_Style` | `"flat"` | Flat (countersunk), Pan, button or socket cap (counterbored) | Screw head style |
| `Screw_Head_Diameter` | `7.5` |  | Screw head diameter across the top, as measured |
| `Screw_Head_Height` | `2.2` |  | Screw head height as measured, which sets the counterbore depth of pan heads |
| `Screw_Head_Inset` | `1` |  | Depth of the screw head top below the workpiece face |

<!-- END GENERATED -->

## Printing

- **Material**: PETG; the plate sits against the router base and takes screw clamp load.
- **Orientation**: Workpiece face on the bed, no supports required. The floor of a pan-head counterbore prints as a bridge, so trim any sag before seating the screws.
- **Screws**: At the defaults the stock M4x10 countersunk screws engage the router base as they do with the stock plate. A thicker plate or a deeper `Screw_Head_Inset` needs a longer screw. For pan, button and socket cap screws, set `Screw_Head_Diameter` and `Screw_Head_Height` to your screw: the defaults describe the stock flat head, and a taller head left at 2.2 stands proud of the workpiece face. Their length excludes the head. At the default thickness and inset, a length near 9.5 minus `Screw_Head_Height` engages the router base like the stock screws; a much longer screw can bottom out.
- **Opening**: The bore in the router base, not the plate, limits the bit. The default opening sits just outside that bore, so the printed edge is never the surface nearest the bit even when the hole prints 0.1 to 0.3 mm small. A narrower opening gives small bits more support.
- **Templet guides**: A templet guide clamps between the base and the plate. An opening wider than the guide's flange no longer clamps the guide.
- **Measurements**: The defaults were measured on a stock Makita 454842-8 base protector, shared by the RT0700C, RT0701C and XTR01Z, except `Edge_Chamfer`, which comes from a third-party model of the stock plate. The head seat was measured by caliper on the stock screws and plate; `Screw_Head_Height` is a catalog value.

## Credits

Dimensions were cross-checked against these Printables models:

- https://www.printables.com/model/312858-makita-trim-router-base-plate
- https://www.printables.com/model/647627-makita-router-base-plate
- https://www.printables.com/model/379768-stock-base-plate-for-makita-router-rt0700
