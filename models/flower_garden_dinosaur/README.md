# Flower Garden Dinosaur

Flat, chunky dinosaurs with a peg under one foot and flower sockets in the back.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- Stegosaurus, tyrannosaurus, triceratops and a long-neck sauropod, each one printed piece 14 thick.
- Full-length ribbed taper peg under the foot nearest the middle; the other feet stand on the base.
- One or two sockets in the back. At `Length` 100 two sockets are 30 apart, like the holes of the set's base.
- Rounded edges and blunt horns, plates and spikes. Eye and body lines are cut into both faces.

<!-- BEGIN GENERATED -->

## Parameters

### Dinosaur

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Species` | `"stegosaurus"` | Stegosaurus, Tyrannosaurus, Triceratops, Sauropod | Dinosaur to print |
| `Length` | `100` |  | Length from nose to tail |

### Fit

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Peg_Fit` | `0` |  | Diametral fit added to the peg, larger for tighter |
| `Socket_Fit` | `0` |  | Diametral fit added to the socket bore, larger for looser |

## Presets

- `Tyrannosaurus`
- `Triceratops`
- `Sauropod`

<!-- END GENERATED -->

## Fit

- **Peg**: set `Peg_Fit` from the lying pegs of `flower_garden_fit_gauge`.
- **Sockets**: the bore prints on its side with a flat roof, and the gauge's sockets print upright. Push one of the set's pegs into a back socket and raise `Socket_Fit` if it stops short of its shoulder.
- **Flowers**: a flower head wider than the space beside a socket needs a stem piece under it to clear the head, frill or plates.

## Printing

- **Material**: PETG. PLA pegs are brittle.
- **Orientation**: As modeled, lying on its side. No supports.
- **Size**: `Length` scales the figure and the spacing of the sockets, and keeps the size of the peg, the sockets and the thickness. The shortest length that keeps the socket walls is 82.
