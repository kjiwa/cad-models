# Equation Tile

A square tile whose pattern is traced from an implicit equation, by default `y sin(2x) = x cos(2y)`. It prints as a one-piece relief, as a pocketed base with press-in inlay pieces, or as two bodies for a multi-material printer.

## Features

- The figure is the area where the left side of the equation exceeds the right. `Style` switches it to a line along the curve.
- `Part` picks the relief tile, the inlay base, the inlay pieces, or the field and figure bodies for a multi-material slicer.
- The window sets which part of the plane the tile shows. Neighboring windows at the same scale join into a mosaic.
- `Min_Feature` removes necks, walls and edge slivers too thin to print or handle.

## Equations

`x` and `y` are in radians. `Tile_Size / Window_Span` is the scale, 5 mm per unit by default.

- **Stripes**: `y^Power sin(X_Frequency x) = x^Power cos(Y_Frequency y - Phase)`, with the sign of `x` and `y` kept under the power. Wavy bands run across near the x axis and up near the y axis, and meet in a lattice along the diagonals. The default bands are `pi / 2` wide, 7.85 mm.
  - `Labyrinth` cubes `x` and `y`, which straightens the bands.
  - `Pinwheel` shifts the phase a quarter turn to `y sin(2x) = x sin(2y)`, symmetric about both diagonals.
  - `Mixed_Pitch` packs the upright bands closer than the level ones.
- **Rings**: `sin(x^2 + y^2) = cos(x y)`. The rings get finer away from the origin, so keep `Window_Span` near 8.
- **Chladni**: `cos(m x) cos(n y) + cos(n x) cos(m y) = 0`, with `X_Frequency` as `m` and `Y_Frequency` as `n`. With whole mode numbers and a `Window_Span` of `2 pi` (6.2832) one tile repeats seamlessly.

The stripes equation is not periodic, so no stripes tile repeats. Mirroring it left to right swaps figure and field: in a two-color mosaic the left tiles are the right tiles mirrored with the colors exchanged.

## Mosaic

`Mosaic_NW`, `Mosaic_NE`, `Mosaic_SW` and `Mosaic_SE` are the four 100 mm tiles of a 200 mm picture centered on the origin. For a larger grid keep `Window_Span` and step `Window_Center_X` and `Window_Center_Y` by it.

In the Line style the line along `x = 0` lies on the seam between the left and right tiles, and each half is dropped as narrower than `Min_Feature`. Set `Min_Feature` below half of `Line_Width` to keep it.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"relief"` | Relief Tile, Inlay Base, Inlay Pieces, Multi-Color Field, Multi-Color Figure | Part to print |

### Equation

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Equation` | `"stripes"` | Stripes, Rings, Chladni | Equation that shapes the figure |
| `Power` | `1` |  | Exponent on x and y, stripes only |
| `X_Frequency` | `2` |  | Frequency along x in stripes, first mode number in Chladni |
| `Y_Frequency` | `2` |  | Frequency along y in stripes, second mode number in Chladni |
| `Phase` | `0` |  | Phase shift of the right side in degrees, stripes only |

### Window

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Window_Center_X` | `0` |  | Equation value of x at the tile center |
| `Window_Center_Y` | `0` |  | Equation value of y at the tile center |
| `Window_Span` | `20` |  | Equation units across the tile |

### Tile

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Tile_Size` | `100` |  | Tile edge length |
| `Thickness` | `4` |  | Overall tile thickness |
| `Figure_Depth` | `1.6` |  | Height of the figure above the field, and depth of the inlay |
| `Style` | `"region"` | Region, Line | What the figure covers |
| `Line_Width` | `1.2` |  | Width of the line in the Line style |

### Fit

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Min_Feature` | `1.2` |  | Narrowest figure or field feature kept |
| `Inlay_Clearance` | `0.1` |  | Gap per side between an inlay piece and its pocket |
| `Curve_Resolution` | `0.5` |  | Distance between curve samples, smaller is smoother and slower |

## Presets

- `Inlay_Base`
- `Inlay_Pieces`
- `Multi_Color_Field`
- `Multi_Color_Figure`
- `Line`
- `Labyrinth`
- `Pinwheel`
- `Mixed_Pitch`
- `Rings`
- `Chladni`
- `Mosaic_NE`
- `Mosaic_NW`
- `Mosaic_SE`
- `Mosaic_SW`

<!-- END GENERATED -->

## Printing

- **Relief, one color**: print `relief` as modeled.
- **Relief, two colors on any printer**: print `relief` and change filament at `Thickness - Figure_Depth`, 2.4 mm by default.
- **Inlay, any printer**: print `base` in one color and `inlay` in another, both as modeled. The inlay pieces are mirrored and lie face down, so the bed gives them their visible face. Press each into its pocket; a drop of glue holds a loose one. Pieces are separate, so each can be its own color.
- **Multi-material**: load `field` and `figure` as parts of one object and give each a filament. They share an origin and meet without a gap.
- **Fit test**: `Inlay_Clearance` is the gap on each side. Print `base` and `inlay` at a `Tile_Size` of 30 with `Window_Span` 6 before a full tile, and raise the clearance if the pieces do not press in.
- **Small pieces**: raise `Min_Feature` to drop inlay pieces too small to handle. Use the same value for `base` and `inlay`.
- **Supports**: none.
