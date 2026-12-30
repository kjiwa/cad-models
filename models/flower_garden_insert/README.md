# Flower Garden Insert

A replacement peg held by a screw, a plug for a socket that lost its floor, and a socket bushing for wood. The peg and the plug repair a snapped stem, and the peg and the bushing turn wooden parts into pieces of the set.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Full-length ribbed taper peg with a shoulder disc and a pilot hole in its seat. The screw comes from the other side and gives the peg a steel core.
- Optional through hole, for a machine screw driven from the peg tip with its head forming the tip.
- Tapered collar that grips the stem, or none for mounting on wood.
- Tapered plug that wedges in a socket whose floor broke out and holds a heat-set insert for that screw.
- Flanged socket bushing with the tapered bore and a closed floor, for a drilled hole.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"peg"` | Peg, Plug, Socket | Part to print |

### Peg

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Peg_Fit` | `0` |  | Diametral fit added to the peg, larger for tighter |
| `Collar_Depth` | `8` |  | Depth of the collar that grips the stem (0 to disable) |
| `Collar_Fit` | `0.2` |  | Diametral fit added to the collar bore, larger for looser |
| `Collar_Flare` | `1` |  | Diameter the stem gains from the seat to the collar rim |
| `Shoulder_Diameter` | `13` |  | Diameter of the shoulder disc and collar |
| `Shoulder_Thickness` | `1.6` |  | Thickness of the shoulder disc |

### Screw

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Screw_Diameter` | `2.9` |  | Screw thread diameter (2.9 for a #4 screw, 3 for M3) |
| `Screw_Protrusion` | `10.5` |  | Length of screw that sticks out of the stem end or the wood, measured with the screw in place |
| `Screw_Head_Height` | `0` |  | Height of a screw head that forms the peg tip, for a screw driven from the tip (0 to disable) |

### Plug

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Plug_Wide_Diameter` | `7.95` |  | Socket diameter where the wide end of the plug stops |
| `Plug_Narrow_Diameter` | `7.4` |  | Socket diameter at the narrow end of the plug |
| `Plug_Length` | `9` |  | Length of the plug |
| `Plug_Fit` | `0` |  | Diametral fit added to the plug, larger to stop nearer the socket mouth |
| `Insert_Diameter` | `4` |  | Hole diameter for the heat-set insert pressed into the wide end |
| `Insert_Length` | `5.7` |  | Length of the heat-set insert |

### Socket

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Bushing_Diameter` | `12.7` |  | Bushing outer diameter (12.7 for a 1/2 in drilled hole) |
| `Socket_Fit` | `0` |  | Diametral fit added to the socket bore, larger for looser |
| `Flange_Diameter` | `16` |  | Diameter of the flange at the socket mouth |
| `Flange_Thickness` | `1.2` |  | Thickness of the flange at the socket mouth |

## Presets

- `Wood_Peg`
- `Wood_Socket`
- `Stem_Plug`
- `Plug_Peg`

<!-- END GENERATED -->

## Screw

Use a #4 pan head or round head screw that forms its own thread, such as a wood or sheet metal screw. A countersunk head wedges into the hole it sits on. Put the screw in place first, measure how far it sticks out, and set `Screw_Protrusion`. The pilot hole is 1 deeper than that and stops short of the peg tip.

Set `Screw_Head_Height` to the height of a socket head to drive a machine screw from the peg tip instead. The peg is that much shorter, the hole runs through it and `Screw_Protrusion` is unused. With a collar, the stem seat closes over the bore in two layers, a slot and then a square, so it prints without supports.

## Heat-set insert

The plug takes a heat-set insert in its wide end. A machine screw passes down through the peg into it, so tightening pulls the insert against the ledge under it and the plug into the socket's taper. The `Stem_Plug` preset takes an M3 insert 5.7 long in a 4 hole.

- **Insert**: measure yours. Set `Insert_Length` to its length and `Insert_Diameter` to the hole its maker recommends, close to the width of its smooth leading end. A pocket that leaves less than 1.6 of plug around it is refused.
- **Setting**: drill a 5/16 in hole in scrap wood and stand the plug in it narrow end down. Press the insert into the wide face, leading end first, with a soldering iron until it is flush.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, the peg with its collar rim on the bed, the plug with its wide end on the bed and the socket with its flange on the bed. No supports.
- **Settings**: As for [flower_garden_fit_gauge](../flower_garden_fit_gauge/README.md#printing).

## Stem repair

For a stem that snapped where the peg begins, which leaves the socket open at its floor.

1. Square the broken stem end with a knife or sandpaper.
2. Drop the screw down the socket, head up, so its thread comes out of the hole at the break. Measure how far it sticks out and set `Screw_Protrusion`. A 1/2 in screw sticks out about 10.5.
3. Measure the stem at the break and at `Collar_Depth` above it, and set `Collar_Flare` to the difference.
4. Print the peg and slide the collar over the stem. Raise `Collar_Fit` if it does not slide on.
5. Drive the screw from inside the socket with a long thin driver until the peg seats, and stop when snug. It first pierces a one-layer skin at the stem seat, left so the seat prints flat.
6. Check that another piece still plugs into the socket, then pull and bend the joint hard before returning it to a child.

### Broken socket floor

For a stem whose socket floor broke out with the peg, which leaves no seat for a screw head in the socket. A plug wedges in the socket's taper and holds an insert, and the screw goes in from the peg tip. Use the `Stem_Plug` and `Plug_Peg` presets with an M3 heat-set insert 5.7 long, an M3 x 25 socket head cap screw and a 2.5 hex key. The collar of `Plug_Peg` is 14 deep, so it backs the thin stem wall wherever the plug wedges.

1. Cut the stem off square just above the floor, 30 to 31.5 from the socket mouth, and sand the end flat. Do not take it shorter. [flower_garden_trim_jig](../flower_garden_trim_jig/README.md#use) sets the length and checks it.
2. Print the plug and the peg. In the slicer preview, the two layers where the collar closes show a slot, then a square.
3. Slide the peg's collar over the stem end and measure from the socket mouth to the collar's top. A seated stem reads its length from the mouth less 14. More than 0.5 over that, the collar jams: raise `Collar_Fit` by 0.1 for each 1 over and print again.
4. Before setting the insert, measure the socket's depth beside its wall. Drop the plug in narrow end first, press it home with a rod and measure from the mouth to its top. In a socket 32 deep it belongs 18 to 21 down, without rocking, and at least 10 less than the socket's depth, so it stops on the taper and not on what is left of the floor. Otherwise change `Plug_Fit` by 0.06 for each 1 the plug has to move to reach 19.5, positive toward the mouth, and print again. Below about -0.4 the plug is refused, because the wall around the insert gets too thin. A plug that rocks has the wrong taper: change `Plug_Narrow_Diameter` alone. Push it back out through the floor opening with the hex key.
5. Set the insert as under [Heat-set insert](#heat-set-insert). Repeat the plug reading of step 4; a bulge shows as a shallower reading.
6. Slide the peg's collar over the stem and seat the plug from the mouth. Pass the screw through the peg tip and the floor opening into the plug, and tighten it until snug. If the screw binds, clear the opening with a 1/8 in bit turned by hand.
7. Finish with step 6 above. No glue: it does not hold the stem plastic on a flexing joint, and a glued peg cannot be retightened or replaced.

## Wood

- **Peg**: use the `Wood_Peg` preset. Drive the screw through the wooden part from behind into the peg, with `Screw_Protrusion` set to the length that comes through. The disc seats on the wood.
- **Socket**: use the `Wood_Socket` preset, drill a 1/2 in hole at least 15 deep and glue the bushing in with epoxy or cyanoacrylate. Wood glue does not hold PETG well. Pull test each insert before giving it to a child.
