# Flower Garden Insert

A replacement peg held by a screw, and a socket bushing for wood. The peg repairs a snapped stem, and both turn wooden parts into pieces of the set.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Full-length ribbed taper peg with a shoulder disc and a pilot hole in its seat. The screw comes from the other side and gives the peg a steel core.
- Optional pocket for a heat-set insert, pressed in from the peg tip and pulled against a ledge by a machine screw.
- Tapered collar that grips the stem, or none for mounting on wood.
- Flanged socket bushing with the tapered bore and a closed floor, for a drilled hole.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"peg"` | Peg, Socket | Part to print |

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
| `Insert_Diameter` | `0` |  | Hole diameter for a heat-set insert pressed in from the peg tip (0 to disable) |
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
- `Heat_Set_Peg`

<!-- END GENERATED -->

## Screw

Use a #4 pan head or round head screw that forms its own thread, such as a wood or sheet metal screw. A countersunk head wedges into the hole it sits on. Put the screw in place first, measure how far it sticks out, and set `Screw_Protrusion`. The pilot hole is 1 deeper than that and stops short of the peg tip.

## Heat-set insert

Set `Insert_Diameter` to hold the peg with a machine screw and a heat-set insert in place of a screw that forms its own thread. The screw passes a clearance hole from the seat. The insert sits in a pocket that runs out through the peg tip, so tightening pulls it against the ledge under it. The `Heat_Set_Peg` preset takes an M3 insert 5.7 long in a 4 hole and an M3 screw that sticks out 14, which an M3 x 16 does in the stem repair.

- **Insert**: measure yours. Set `Insert_Length` to its length and `Insert_Diameter` to the hole its maker recommends, close to the width of its smooth leading end.
- **Screw**: socket head cap or pan head, flat under the head. Set `Screw_Diameter`, put the screw in place, measure how far it sticks out and set `Screw_Protrusion`. Its end then comes flush with the far end of the insert. A protrusion of `Shoulder_Thickness` plus 12.5 brings the insert up to the rounded rim of the peg tip, the highest it goes. A shorter one leaves it deeper, where setting it takes a soldering tip thinner than the pocket.
- **Setting**: a machine screw does not cut through the skin at the stem seat, so first push a 3 drill bit down the pocket from the tip to clear it. Press the insert in from the tip, leading end first, until it stops on the ledge. Once it has cooled, turn the screw into it by hand from the seat. If plastic pushed ahead of the insert blocks the hole, clear it with the drill bit from the seat. Try the peg in a socket and file down any rib the heat has swollen.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, the peg with its collar rim on the bed and the socket with its flange on the bed. No supports.
- **Settings**: As for [flower_garden_fit_gauge](../flower_garden_fit_gauge/README.md#printing).

## Stem repair

For a stem that snapped where the peg begins, which leaves the socket open at its floor.

1. Square the broken stem end with a knife or sandpaper.
2. For a machine screw and a heat-set insert, drill the hole at the break to clear the thread, 1/8 in for M3. The screw then clamps the peg and does not thread into the stem.
3. Drop the screw down the socket, head up, so its thread comes out of the hole at the break. Measure how far it sticks out and set `Screw_Protrusion`. A 1/2 in screw sticks out about 10.5.
4. Measure the stem at the break and at `Collar_Depth` above it, and set `Collar_Flare` to the difference.
5. Print the peg, set the heat-set insert if it takes one, and slide the collar over the stem. Raise `Collar_Fit` if it does not slide on.
6. Drive the screw from inside the socket with a long thin driver until the peg seats, and stop when snug. A screw that forms its own thread first pierces a one-layer skin at the stem seat, left so the seat prints flat.
7. Check that another piece still plugs into the socket, then pull and bend the joint hard before returning it to a child.

## Wood

- **Peg**: use the `Wood_Peg` preset. Drive the screw through the wooden part from behind into the peg, with `Screw_Protrusion` set to the length that comes through. The disc seats on the wood.
- **Socket**: use the `Wood_Socket` preset, drill a 1/2 in hole at least 15 deep and glue the bushing in with epoxy or cyanoacrylate. Wood glue does not hold PETG well. Pull test each insert before giving it to a child.
