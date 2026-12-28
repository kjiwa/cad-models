# Equation Tile

A square tile whose pattern is traced from an implicit equation, by default `y sin(2x) = x cos(2y)`. It prints as a one-piece relief, as a pocketed base with press-in inlay pieces, or as two bodies for a multi-material printer.

## Features

- The figure is a raised line along the curve. `Style` switches it to the area where the left side of the equation exceeds the right.
- `Part` picks the relief tile, the inlay base, the inlay pieces, or the field and figure bodies for a multi-material slicer.
- The window sets which part of the plane the tile shows. Neighboring windows at the same scale join into a mosaic.
- `Min_Feature` removes necks, walls and edge slivers too thin to print or handle.
- `Connector` adds loose keys or jigsaw tabs that lock neighboring tiles.

## Equations

`x` and `y` are in radians. `Tile_Size / Window_Span` is the scale, 5 mm per unit by default.

- **Stripes**: `y^Power sin(X_Frequency x) = x^Power cos(Y_Frequency y - Phase)`, with the sign of `x` and `y` kept under the power. Wavy bands run across near the x axis and up near the y axis, and meet in a lattice along the diagonals. The default bands are `pi / 2` wide, 7.85 mm.
  - `Labyrinth` cubes `x` and `y`, which straightens the bands.
  - `Pinwheel` shifts the phase a quarter turn to `y sin(2x) = x sin(2y)`, symmetric about both diagonals.
  - `Mixed_Pitch` packs the upright bands closer than the level ones.
- **Rings**: `sin(x^2 + y^2) = cos(x y)`. The rings get finer away from the origin, so keep `Window_Span` near 8.
- **Chladni**: `cos(m x) cos(n y) + cos(n x) cos(m y) = 0`, with `X_Frequency` as `m` and `Y_Frequency` as `n`. With whole mode numbers and a `Window_Span` of `2 pi` (6.2832) one tile repeats seamlessly.

The stripes equation is not periodic, so no stripes tile repeats. The line `x = 0` solves it for every `y`, which is the straight line up the middle. Mirroring the equation left to right swaps the two sides: in a two-color Region mosaic the left tiles are the right tiles mirrored with the colors exchanged.

## Mosaic

`Mosaic_NW`, `Mosaic_NE`, `Mosaic_SW` and `Mosaic_SE` are the four 100 mm tiles of a 200 mm picture centered on the origin. For a larger grid keep `Window_Span` and step `Window_Center_X` and `Window_Center_Y` by it. The line along `x = 0` lies on the seam between the left and right tiles, and each tile carries half of its width: at the tile edge a line is kept down to half of `Line_Width`.

## Connectors

`Connector` locks neighboring tiles. It is off by default; the mosaic and `Chladni` presets use loose keys.

- **Loose keys**: every edge gets blind pockets in the underside, and a separate dog-bone key bridges each seam. All four edges are alike, so mosaic tiles, repeated tiles and mirrored copies all lock. The `keys` part prints `2 * Connector_Count` keys, one tile's share.
- **Jigsaw tabs**: the tile carries tabs on its right and top edges and pockets on its left and bottom edges. There are no loose parts, but a tile fits one way round: mirrored copies do not join, and a lone tile has tabs standing out of two sides.

The pockets are cut from below to half of the layer under the figure, so the top face and the square outline do not change. `relief`, `base` and `field` carry the connectors.

### Fit gauge

The `gauge` part finds `Connector_Clearance` for your printer and filament before you print tiles. It prints two mirrored bars and three keys. Each bar has three pockets, marked by notches in its back edge: one notch is `Connector_Clearance` less 0.05, two is the value as set, three is 0.05 more.

Lay the bars face down with their pocket edges together and press a key across each pair. Use the clearance of the tightest pair whose key presses in by hand and closes the seam. If none does, or all are loose, change `Connector_Clearance` by 0.1 and print the gauge again. Tabs share the fit.

<!-- BEGIN GENERATED -->

## Parameters

### Part

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Part` | `"relief"` | Relief Tile, Inlay Base, Inlay Pieces, Multi-Color Field, Multi-Color Figure, Connector Keys, Connector Fit Gauge | Part to print |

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
| `Style` | `"line"` | Line, Region | A line along the curve, or the region on one side of it, which the inlay parts need |
| `Line_Width` | `1.2` |  | Width of the line in the Line style |

### Fit

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Min_Feature` | `1.2` |  | Narrowest figure or field feature kept |
| `Inlay_Clearance` | `0.1` |  | Gap per side between an inlay piece and its pocket |
| `Curve_Resolution` | `1` |  | Distance between curve samples, smaller is smoother and slower |

### Connectors

| Parameter | Default | Options | Description |
| --- | --- | --- | --- |
| `Connector` | `"none"` | None, Loose Keys, Jigsaw Tabs | How neighboring tiles lock together |
| `Connector_Count` | `2` | 1 to 6, step 1 | Connectors on each tile edge |
| `Connector_Length` | `16` |  | Length of a key across the seam, twice the reach of a tab |
| `Connector_Width` | `6` |  | Width of a connector lobe |
| `Connector_Clearance` | `0.15` |  | Gap per side between a key or tab and its pocket |

## Presets

- `Region`
- `Inlay_Base`
- `Inlay_Pieces`
- `Multi_Color_Field`
- `Multi_Color_Figure`
- `Connector_Keys`
- `Connector_Fit_Gauge`
- `Jigsaw_Tabs`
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
- **Inlay, any printer**: use the Region style, as `Inlay_Base` and `Inlay_Pieces` do; a line is too thin to press in. Print `base` in one color and `inlay` in another, both as modeled. The inlay pieces are mirrored and lie face down, so the bed gives them their visible face. Press each into its pocket; a drop of glue holds a loose one. Pieces are separate, so each can be its own color.
- **Multi-material**: load `field` and `figure` as parts of one object and give each a filament. They share an origin and meet without a gap.
- **Fit test**: `Inlay_Clearance` is the gap on each side. Print `base` and `inlay` at a `Tile_Size` of 30 with `Window_Span` 6 before a full tile, and raise the clearance if the pieces do not press in.
- **Small pieces**: raise `Min_Feature` to drop inlay pieces too small to handle. Use the same value for `base` and `inlay`.
- **Connectors**: keys and tabs print flat on the bed. Lay keyed tiles face down and press a key across each seam; lower a tabbed tile onto its neighbor's tabs. `Connector_Clearance` is the gap on each side; find it with the fit gauge.
- **Supports**: none. The pocket ceilings bridge.
