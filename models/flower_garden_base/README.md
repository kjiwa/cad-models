# Flower Garden Base

Base tile with a grid of holes that take the pegs of the set's pieces.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Solid tile, 12 tall like the set's own base, with holes 30 apart.
- A tile is 30 wide per column and 30 long per row, so tiles laid side by side continue the grid.
- Rounded corners and edges.

<!-- BEGIN GENERATED -->

## Parameters

### Grid

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Columns` | `3` | 1 to 6 | Number of holes across the tile |
| `Rows` | `3` | 1 to 6 | Number of holes along the tile |

### Fit

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Socket_Fit` | `0` |  | Diametral fit added to the holes, larger for looser |

<!-- END GENERATED -->

## Fit

- **Holes**: set `Socket_Fit` from the upright sockets of `flower_garden_fit_gauge`.
- **Seating**: a peg is 13 long and the tile 12 tall. A peg stops 1 proud, with its tip level with the underside, so the tile stays flat on a table.

## Printing

- **Material**: PETG.
- **Orientation**: As modeled, top face down. No supports.
- **Settings**: As for [flower_garden_fit_gauge](../flower_garden_fit_gauge/README.md#printing).
- **Size**: The smallest tiles are 2 by 2 and 3 by 1. A smaller one is refused: it is shorter corner to corner than 66, and the diagonal of the small-parts test cylinder for children under 3, 57 long by 32 wide, is 65.
