# Router Flush Trim Base

A flush trim base for a DeWalt DW618 router on its fixed base (DW6184), for trimming proud edge banding level with a panel. The plate is cut from 12 mm sheet stock; the printer supplies the jig that lays out its holes and the handle that holds it down.

![The base on a panel, trimming edge banding](images/assembly.png)

## Features

- A flat reference surface rides the panel behind the bit. In front of the shoulder the plate is relieved by `Relief_Depth`, so banding that stands proud passes under it to a bottom-cutting bit set level with the reference surface.
- The router's weight sits in front of the reference surface, so the shoulder starts close behind the bit and a handle far behind it holds the plate down.
- The plate mounts on the four screws of the stock sub-base. The fixed base has three more threaded holes, which the plate does not use: the screws carry almost no load in use, since the base presses down on the plate and the hand presses the plate onto the panel.
- The jig hooks over the front end and one side of the plate blank and marks the four screws, the bit axis and the shoulder line, so no hole is laid out by measuring.
- The screw holes are oversize, as on the stock sub-base. A 7/32" hole leaves 0.7 a side around a #8 screw, against 0.15 of print error, 0.2 of registration and 0.3 of drill wander.
- `Part` renders the jig to print, the finished plate, the jig on the blank, or the assembly. `Show_Dimensions` adds the callouts of the drawings below.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"jig"` | Jig, Plate, Layout, Assembly | Part to render |

### Plate

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Plate_Width` | `152.4` |  | Plate width |
| `Plate_Length` | `381` |  | Plate length |
| `Plate_Thickness` | `12` |  | Plate thickness |
| `Bit_Distance` | `76.2` |  | Distance from the front end to the bit axis |
| `Corner_Radius` | `6` |  | Radius of the plate corners |

### Relief

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Relief_Depth` | `3` |  | Depth of the relief cut into the reference face around the bit |
| `Shoulder_Distance` | `20` |  | Distance from the bit axis back to the shoulder where the reference surface starts |
| `Bit_Hole_Diameter` | `34.925` |  | Diameter of the bit hole |

### Handle

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Handle_Distance` | `250` |  | Distance from the bit axis back to the handle bolt (0 to disable) |
| `Handle_Bolt_Diameter` | `6.5` |  | Handle bolt hole diameter |

### Jig

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Jig_Thickness` | `5` |  | Jig thickness |
| `Lip_Height` | `8` |  | Height of the lips that hook over the plate edges |
| `Lip_Width` | `6` |  | Width of the lips |
| `Marking_Hole_Diameter` | `3.4` |  | Diameter of the marking holes |

### Screw Holes

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Screw_Circle_Diameter` | `132` |  | Diameter of the circle through the four sub-base screws |
| `Screw_Angle` | `45` | 0 to 89.5, step 0.5 | Angle of the first screw from the plate's width axis |
| `Screw_Hole_Diameter` | `5.556` |  | Screw shank hole diameter |
| `Counterbore_Diameter` | `11.1125` |  | Diameter of the counterbore for the screw head |
| `Screw_Seat_Thickness` | `5` |  | Plate thickness left under the screw head |

### Preview

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Show_Dimensions` | `false` |  | Draw dimension callouts on the plate and layout parts |

## Presets

- `Plate`
- `Layout`
- `Assembly`

<!-- END GENERATED -->

## Building

### Stock and hardware

- **Plate**: 152.4 x 381 x 12 (6 x 15"). Prefinished plywood works and cuts with any crosscut or combination blade. Paper or cloth phenolic (Bakelite, LE Garolite) is stiffer and wears better: cut it with a carbide triple-chip blade of 60 to 80 teeth, a slow feed, a zero-clearance insert, dust collection and a respirator. For 1/2" sheet set `Plate_Thickness` to 12.7. Avoid glass-epoxy grades (G-10, FR-4), which are abrasive and make hazardous dust.
- **Base screws**: Four #8-32 pan head machine screws, 2.5 longer than the stock sub-base screws, since the plate leaves 5 under the head where the stock sub-base leaves about 2.6. Check the thread against a stock screw before buying.
- **Handle**: A 1/4"-20 x 2-1/2" flat head machine screw and a 1/4"-20 hex nut, with the printed handle and cap.
- **Bits**: 1/8" brad point, 7/16" Forstner or brad point, 7/32", 1-3/8" Forstner, 1/4", and an 82 degree countersink.
- **Router bit**: A bottom-cutting bit wider than the banding, such as a 3/4" mortising bit. A wider bit is not better: any tilt digs in by the bit radius times the tilt.

![Reference face of the plate](images/plate-bottom.png)

![Side of the plate at the screws](images/plate-side.png)

### Steps

1. **Check the jig.** Unplug the router, remove the sub-base and set the base upside down. Lay the jig on it, lips up, and drop a 1/8" drill shank through each of the four screw marking holes into a threaded hole. All four should enter together. If one misses its hole, stop: measure center to center across two opposite threaded holes and set `Screw_Circle_Diameter` to that.

   ![The jig](images/jig.png)

2. **Cut the blank** to 152.4 x 381, square, with the best face as the reference face.

3. **Mark.** Lay the blank reference face up. Hook the jig over the front end and one side, clamp it, and mark the four screws and the bit axis with a 1/8" brad point. Pencil the shoulder through the two slots, then join the two lines across the blank.

   ![The jig on the blank](images/layout.png)

4. **Cut the relief** 3 deep from the front end to the shoulder line, on a router table with the mortising bit or with a dado stack.

5. **Drill the screw holes.** Counterbore 7/16" at each screw mark to leave 5 under the head: 4 deep in the relief, 7 deep in the reference surface. Then drill 7/32" through.

6. **Bore the bit hole** 1-3/8" at the bit axis mark.

7. **Drill the handle hole** 1/4" on the centerline, 326 from the front end. Countersink it from the reference face until the screw head sits just below the surface.

8. **Finish.** Round the corners to 6, break every edge, and ease the shoulder so it does not catch on the panel. Seal the cut surfaces and wax the reference face.

9. **Assemble.** Push the flat head screw up through the plate and the handle, drop the nut into the handle's pocket, tighten, and press in the cap. Screw the plate to the base in whichever of the four positions puts the base handles where you want them.

   ![The handle](images/handle.png)

10. **Set the bit.** With the router unplugged and the plate on a flat surface, lower the bit until it just grips a sheet of paper, and lock it. Test on scrap: the banding should finish a paper's thickness proud, ready to sand.

    ![Bit, relief and banding from the side](images/assembly-side.png)

In use, keep the reference surface on the panel and the handle pressed down, and run the bit along the banding.

## Printing

- **Jig**: The default part. Print it flat face down, lips up, with no supports. PLA or PETG, 0.2 mm layers. If a marking hole prints tight, clear it with the 1/8" bit.
- **Handle**: The `Flush_Trim_Base_Handle` and `Flush_Trim_Base_Handle_Cap` presets of [`models/knob`](../knob), printed as its README describes.
- **Measurements**: The screw circle was measured on a DW6184 and matches the two models credited below. The screw thread comes from a router table manufacturer's mounting chart.

## Credits

Dimensions were cross-checked against these Printables models:

- https://www.printables.com/model/1191489-dewalt-dw618-plate
- https://www.printables.com/model/516369-base-pour-toupie-dewalt-dw618
