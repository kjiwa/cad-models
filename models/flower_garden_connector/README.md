# Flower Garden Connector

Extender, elbow and splitter that plug between the pieces of a flower stack.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Extender to add height, elbow to lean a stack, and splitter with two or three branches.
- One flat printed piece 14 thick, with a full-length ribbed taper peg on one end and a socket in the end of each leg.
- Rounded edges, end faces and inside corners.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"extender"` | Extender, Elbow, Splitter | Connector to print |

### Stem

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Stem_Length` | `60` |  | Length from the peg shoulder to a socket mouth along the centerline |

### Elbow

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Bend_Angle` | `30` | 0 to 90 | Angle the upper half of the elbow leans from the lower half |

### Splitter

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Branch_Count` | `2` | 2 to 3 | Number of branches on the splitter |
| `Branch_Angle` | `60` | 60 to 90 | Angle between neighboring branches of the splitter |

### Fit

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Peg_Fit` | `0` |  | Diametral fit added to the peg, larger for tighter |
| `Socket_Fit` | `0` |  | Diametral fit added to the socket bore, larger for looser |

## Presets

- `Elbow`
- `Splitter`

<!-- END GENERATED -->

## Fit

- **Peg**: set `Peg_Fit` from the lying pegs of `flower_garden_fit_gauge`.
- **Sockets**: set `Socket_Fit` from the lying sockets of `flower_garden_fit_gauge`.
- **Offset**: the peg lies on the bed face, so its axis is 3.8 off the plane of the sockets, and each connector shifts a stack by that much across its thickness.
- **Flowers**: flower heads on neighboring splitter branches are wider than the gap between the mouths, so put extenders under them.
- **Splitter angle**: a narrower `Branch_Angle` needs a longer `Stem_Length`: 60 degrees needs 56, and 90 degrees needs 48.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, lying. No supports.
- **Settings**: As for [flower_garden_fit_gauge](../flower_garden_fit_gauge/README.md#printing).
- **Size**: the default `Stem_Length` keeps every part longer than the 65 diagonal of the small-parts test cylinder for children under 3, 57 long by 32 wide. A shorter extender can fit inside it, as can a shorter elbow bent sharply.
