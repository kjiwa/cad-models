# Makita Router Base Plate

A 3D-printable replacement base plate for a Makita trim router (RT0700C, RT0701C, XTR01Z) with a wider bit opening, so a 1-1/4" bit passes where the stock 1-3/16" opening stops it.

## Features

- The bit axis is at the plate center and the flat edge sits `Flat_Distance` from it, as on the stock plate.
- Four countersunk M4 screw holes match the stock hole pattern, each with a short straight recess before the 90 degree countersink.
- `Opening_Diameter` sets the bit opening; the build refuses an opening that comes within 2 mm of a screw head.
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
| `Screw_Head_Diameter` | `8.5` |  | Countersink diameter at the workpiece face |
| `Screw_Head_Recess` | `1.25` |  | Depth of the straight head recess before the 90 degree countersink |

<!-- END GENERATED -->

## Printing

- **Material**: PETG; the plate sits against the router base and takes screw clamp load.
- **Orientation**: Workpiece face on the bed, no supports required.
- **Screws**: The stock M4x10 countersunk screws fit at the default 6 mm thickness; check the screw length again if you change `Plate_Thickness`.
- **Opening**: The base bore behind the plate is 36 mm on a stock router, which is what limits the bit. The default 37 mm opening sits 1 mm outside it, so the printed edge is never the surface nearest the bit even when the hole prints 0.1 to 0.3 mm small. A narrower opening gives small bits more support; keep it at least the bit diameter plus 3 mm.
- **Templet guides**: A templet guide clamps between the base and the plate. An opening wider than the guide's flange no longer clamps the guide.
- **Measurements**: The defaults were measured on a stock Makita 454842-8 base protector, shared by the RT0700C, RT0701C and XTR01Z, except `Edge_Chamfer` and `Screw_Head_Recess`, which come from a third-party model of the stock plate.

## Credits

Dimensions were cross-checked against these Printables models:

- https://www.printables.com/model/312858-makita-trim-router-base-plate
- https://www.printables.com/model/647627-makita-router-base-plate
- https://www.printables.com/model/379768-stock-base-plate-for-makita-router-rt0700
