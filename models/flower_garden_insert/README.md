# Flower Garden Insert

A replacement peg held by a screw, and a socket bushing for wood. The peg repairs a snapped stem, and both turn wooden parts into pieces of the set.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Ribbed taper peg with an axial screw hole and a shoulder disc. The screw gives the joint a steel core and its head forms the peg tip.
- Collar that grips the stem, or none for screwing to wood.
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
| `Screw_Diameter` | `3.5` |  | Screw thread diameter (3.5 for a #6 screw) |
| `Screw_Length` | `19.05` |  | Screw length under the head (19.05 for 3/4 in) |
| `Screw_Engagement` | `8.5` |  | Depth the screw enters the stem or wood |
| `Screw_Head_Diameter` | `7` |  | Screw head diameter, measured on the screw used |
| `Screw_Head_Height` | `2.4` |  | Screw head height, measured on the screw used |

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

Measure the screw and set `Screw_Length`, `Screw_Head_Diameter` and `Screw_Head_Height` before printing. The head defaults are nominal #6 pan head sizes that have not been checked against a screw. The printed peg length is `Screw_Length` - `Screw_Engagement` - `Shoulder_Thickness`.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, the peg with its collar rim on the bed and the socket with its flange on the bed. No supports.

## Stem repair

1. Square the broken stem end with a knife or sandpaper.
2. Get a #6 pan head or round head screw, 3/4 in long. Do not use a countersunk screw, which wedges the peg apart.
3. Measure the stem at the break and at `Collar_Depth` above it, and set `Collar_Flare` to the difference. Print the peg and slide the collar over the stem. Raise `Collar_Fit` if it does not slide on.
4. Drive the screw by hand until the peg seats, and stop when snug. It first pierces a one-layer skin at the stem seat, left so the seat prints flat. A screw that spins free has stripped the bore.
5. Pull and bend the joint hard before returning it to a child.

## Wood

- **Peg**: use the `Wood_Peg` preset and screw it to the part. The disc seats on the wood.
- **Socket**: use the `Wood_Socket` preset, drill a 1/2 in hole at least 15 deep and glue the bushing in with epoxy or cyanoacrylate. Wood glue does not hold PETG well. Pull test each insert before giving it to a child.
