# Flower Garden Base

Base tile with a grid of holes that take the pegs of the set's pieces.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Solid tile, 14 tall, with through holes 30 apart like the holes of the set's base.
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
- **Height**: the set's base is 12 tall and a peg 13 long. The tile is 14 tall, so a peg pushed in to its shoulder stays clear of the table and the tile lies flat.

## Printing

- **Material**: PETG.
- **Orientation**: As modeled, top face down. No supports.
- **Settings**: As for [flower_garden_fit_gauge](../flower_garden_fit_gauge/README.md#printing).
- **Size**: The smallest tiles are 2 by 2 and 3 by 1. A smaller one is refused: it is shorter corner to corner than 66, and the diagonal of the small-parts test cylinder for children under 3, 57 long by 32 wide, is 65.
