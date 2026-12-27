# Flower Garden Fit Gauge

A test print that finds the peg and socket fit for your printer and filament before you print parts for the set.

Compatible with the Doloowee Flower Garden building set; not affiliated with Doloowee.

## Features

- A bar of five tapered through sockets, five lying pegs on handles and five upright pegs on pads.
- Each socket and peg steps the diameter by `Fit_Step` around nominal and is marked with notches.
- One print plate; each peg is its own piece, so it reaches any socket or base hole.

<!-- BEGIN GENERATED -->

## Parameters

### Gauge

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Fit_Step` | `0.2` |  | Diameter step between neighboring sockets and between neighboring pegs |
| `Stem_Length` | `12` |  | Length of the stem under each upright peg |

<!-- END GENERATED -->

## Reading the notches

Count the notches beside a socket, or on the back of a peg's handle or pad. Three notches is nominal. Each notch above three adds `Fit_Step` to the diameter, and each notch below three removes it. On this taper 0.1 of diameter moves the seat by 1.3, so a peg that stands proud or sinks past its shoulder tells you how far off the size is.

## Checks

1. Seating, with the set's own pieces:
   - Push an original peg into each printed socket. Note the notch count of the socket it seats in to its shoulder and holds.
   - Push each printed peg into an original socket and into a base hole. Note the notch count of the peg that seats to its shoulder and holds, once for the lying pegs and once for the upright ones. A peg prints a slightly different size in each orientation: use the lying result for parts that print on their side and the upright result for parts that print peg up, such as the insert. The handle stops a lying peg at its shoulder.
   - Push a printed peg into a printed socket and check that a child's pull releases it without jamming.
2. Snap: try to break an upright peg and a lying peg by hand, and note which breaks.

## Printing

- **Material**: PETG, in the filament the parts will use.
- **Orientation**: As modeled. No supports.
