# Flower Garden Insert

A replacement peg held by a screw, and a socket bushing for wood. The peg repairs a snapped stem, and both turn wooden parts into pieces of the set.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Full-length ribbed taper peg with a shoulder disc and a pilot hole in its seat. The screw comes from the other side and gives the peg a steel core.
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
| `Screw_Diameter` | `2.9` |  | Screw thread diameter (2.9 for a #4 screw) |
| `Screw_Protrusion` | `10.5` |  | Length of screw that sticks out of the stem end or the wood, measured with the screw in place |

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

<!-- END GENERATED -->

## Screw

Use a #4 pan head or round head screw that forms its own thread, such as a wood or sheet metal screw. A countersunk head wedges into the hole it sits on. Put the screw in place first, measure how far it sticks out, and set `Screw_Protrusion`. The pilot hole is 1 deeper than that and stops short of the peg tip.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, the peg with its collar rim on the bed and the socket with its flange on the bed. No supports.

## Stem repair

For a stem that snapped where the peg begins, which leaves the socket open at its floor.

1. Square the broken stem end with a knife or sandpaper.
2. Drop the screw down the socket, head up, so its thread comes out of the hole at the break. Measure how far it sticks out and set `Screw_Protrusion`. A 1/2 in screw sticks out about 10.5.
3. Measure the stem at the break and at `Collar_Depth` above it, and set `Collar_Flare` to the difference.
4. Print the peg and slide the collar over the stem. Raise `Collar_Fit` if it does not slide on.
5. Drive the screw from inside the socket with a long thin screwdriver until the peg seats, and stop when snug. It first pierces a one-layer skin at the stem seat, left so the seat prints flat.
6. Check that another piece still plugs into the socket, then pull and bend the joint hard before returning it to a child.

## Wood

- **Peg**: use the `Wood_Peg` preset. Drive the screw through the wooden part from behind into the peg, with `Screw_Protrusion` set to the length that comes through. The disc seats on the wood.
- **Socket**: use the `Wood_Socket` preset, drill a 1/2 in hole at least 15 deep and glue the bushing in with epoxy or cyanoacrylate. Wood glue does not hold PETG well. Pull test each insert before giving it to a child.
