# Flower Garden Stackable

Flower, leaf and platform pieces that stack on the base or on each other and take the next piece in the middle of their heads.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Flower with four to eight petals, leaf with two to four leaves, or a round platform with six more sockets around the middle one.
- One piece: a solid head 3 thick, a 13 column and a full-length ribbed taper peg, with a socket in the middle of the head.
- Rounded edges and inside corners. Petal creases and midribs are cut into the upper face.

<!-- BEGIN GENERATED -->

## Parameters

### Style

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Style` | `"flower"` | Flower, Leaf, Platform | Piece to print |

### Head

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Head_Diameter` | `72` |  | Diameter across the petals or leaves |
| `Petal_Count` | `6` | 4 to 8 | Number of petals on the flower |
| `Leaf_Count` | `2` | 2 to 4 | Number of leaves on the leaf |

### Fit

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Peg_Fit` | `0` |  | Diametral fit added to the peg, larger for tighter |
| `Socket_Fit` | `0` |  | Diametral fit added to the socket bore, larger for looser |

## Presets

- `Leaf`
- `Platform`

<!-- END GENERATED -->

## Fit

- **Peg**: set `Peg_Fit` from the upright pegs of `flower_garden_fit_gauge`.
- **Sockets**: set `Socket_Fit` from the upright sockets of `flower_garden_fit_gauge`.
- **Stacking**: pieces stack 25 apart, like the set's own.
- **Platform**: its sockets are 30 apart, like the holes of the set's base. `Head_Diameter`, `Petal_Count` and `Leaf_Count` do not apply to it.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, head down, peg up. No supports.
- **Settings**: As for [flower_garden_fit_gauge](../flower_garden_fit_gauge/README.md#printing).
- **Size**: `Head_Diameter` is at least 66, longer than the 65 diagonal of the small-parts test cylinder for children under 3, 57 long by 32 wide, so no head fits inside it.
