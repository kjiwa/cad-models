# Flower Garden Fit Gauge

A test print that finds the peg and socket fit for your printer and filament before you print parts for the set.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- A bar of five upright through sockets, a bar of five lying sockets bored parallel to the bed, five lying pegs on handles and five upright pegs on pads.
- Each socket and peg steps the diameter by `Fit_Step` around nominal and is marked with notches.
- One print plate; each peg is its own piece, so it reaches any socket or base hole.
- The `Lying_Sockets` preset prints the lying-socket bar alone.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"plate"` | Plate, Lying Sockets | Part to print |

### Gauge

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Fit_Step` | `0.2` |  | Diameter step between neighboring sockets and between neighboring pegs |
| `Stem_Length` | `12` |  | Length of the stem under each upright peg |

## Presets

- `Lying_Sockets`

<!-- END GENERATED -->

## Reading the notches

Count the notches beside an upright socket, behind a lying socket, or on the back of a peg's handle or pad. Three notches is nominal. Each notch above three adds `Fit_Step` to the diameter, and each notch below three removes it. On this taper 0.1 of diameter moves the seat by 1.3, so a peg that stands proud or sinks past its shoulder tells you how far off the size is.

## Checks

1. Reference: press two of the set's own pieces together. The peg sits proud at rest, seats under some pressure, and the pair holds when turned upside down.
2. Seating, against that pair. Report the notch count of the station that behaves the same, for each in turn:
   - Upright sockets, with an original peg.
   - Lying sockets, with an original peg.
   - Lying pegs, in an original socket and a base hole. The handle stops a lying peg at its shoulder.
   - Upright pegs, in an original socket and a base hole.

   A peg or socket prints a slightly different size in each orientation: use the lying result for parts that print on their side and the upright result for parts that print upright, such as the insert.
3. Push a printed peg into a printed socket and check that a child's pull releases it without jamming.
4. Snap: try to break an upright peg and a lying peg by hand, and note which breaks.

## Printing

Print every Flower Garden part with the settings the gauge was printed with, or the fit does not carry over.

- **Material**: PETG, in the filament the parts will use.
- **Orientation**: As modeled. No supports.
- **Perimeters**: 5, so the peg core is solid.
- **Layer Height**: 0.20.
- **First Layer**: Keep the slicer's elephant foot compensation (0.2 in PrusaSlicer's presets): the lying pegs' rib crests are first-layer features.
- **Seam**: Aligned, not random, which scatters bumps over the tapers.
- **Bed**: Textured sheet for PETG. No brim.
