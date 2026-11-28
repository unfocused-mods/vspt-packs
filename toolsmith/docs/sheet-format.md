# Sheet format (`materials/src/<domain>/<texture>.mat`)

A sheet holds your decisions for one texture. `vsmat.py init` writes a scaffold;
`vsmat.py build` compiles it. Lines starting with `#` are comments, except inside grids.

```
texture = block/stone/brick/example
domain = game
contract = 1.1
size = 8x8
tile = wrap
normal_strength = 1.0
tilt = 25
status = done
notes = fired clay bricks in lime mortar. Dark specks are pigment, not pits.

[legend]
b = @stone.brick f0.4           # brick face; painted top-light flattened
w = @stone.brick r0.65 f0.4     # worn, smoother brick centre (one-off override)
m = @stone.mortar f0.7          # mortar, sits low; was painted dark, so flatten strongly

[surface]
mmmmmmmm
bbbmbbbb
bwbmbwwb
bbbmbbbb
mmmmmmmm
bmbbbbmb
bmbwwbmb
bmbbbbmb

[height]
22222222
55525555
55525555
55525555
22222222
52555525
52555525
52555525
```

(An 8x8 illustration; real sheets are the texture's full size.)

## Header

| Key | Meaning |
| --- | --- |
| `texture`, `domain`, `size`, `contract` | written by `init`; leave alone |
| `tile` | `wrap` (default): normals are derived across the texture edge, for tiling block faces. `clamp`: items, entity skins, anything that does not repeat |
| `normal_strength` | multiplies the slope derived from height. 1.0 is literal: one digit step between neighbours tilts the facet about 14 degrees. Lower it (0.5) for soft surfaces rather than flattening the height grid |
| `overlay` | `true` for textures the game composites over a host texture (ores, damage decals, moss and lichen overlays, resin). Empty texels then count as the host surface at height 4, so a crack is recessed against it and a nugget stands proud of it; without it (cutout foliage) an empty neighbour is air and gives no bevel. Note a ONE-texel-wide crack still has a flat normal: its walls are the host's texels. An overlay whose alpha never reaches 0.5 is still worth authoring: contract 1.3 sets its replacement threshold at half the texture's own peak alpha, so a soft wash (dust, footsteps, a faint crack decal) does carry its material. Author every texel the artist drew, not only those above 0.5 |
| `tinted` | `true` for opaque textures the game multiplies by a climate or season tint (grass coverage). Their base colour may exceed the 0.9 ceiling, because the ceiling applies after the tint. Translucent foliage is treated as tinted automatically |
| `delight_columns`, `delight_rows` | 0-1. Removes a broad painted luminance gradient ACROSS the columns (or rows) from the base colour, keeping hue and local detail: the cylinder shading that makes a cube log look round (dark edge columns, light centre), or a lit-from-above wash down a whole texture. 0.85 is typical. `init --detrend columns` sets it and also makes the height and cluster drafts ignore the gradient |
| `round_columns`, `round_rows` | degrees of outward lean at the tile edges, 0 at the centre: a cylinder in the normals, so a log's roundness comes from real light instead of paint. 20-30 for logs. Leaves the height grid alone. For several cylinders side by side (a bundle of small logs), give how many after the degrees, `round_columns = 10 x2`, or their width in texels, `round_columns = 10 period 16`; `offset <texels>` (fractions allowed, may be negative) moves where the first one starts, so the seams fall on the joints: `round_columns = 10 x2 offset -0.5` for joints centred on columns 15 and 31 of a 32-wide tile. Each cylinder gets the same lean, and the pattern repeats across the tile edge when the period divides the tile (the build warns when it does not). Put the roundness here, not in `[height]`: a profile laid under the relief steps the normals in bands |
| `tilt` | degrees of tilt for arrows in the `[normal]` grid. Default 25, at most 60 |
| `class` | only to override the render pass default: `opaque`, `cutout`, `thin`, `glass`, `liquid`. **The tracer does not read it**: it takes glass and liquid from the block's render pass. Say what the texture is anyway, and if the pass is wrong for it, change what ships (`ship_alpha`, the `o` token) |
| `soft_floor` | a number K between 0 and 1: every dielectric entry rises to `max(mean, 0.04 + K x mean)` instead of the library's flat `a` target. At 0.04 / (1 - K) and above the art is left as painted; darker art rises gently in its own order. For a family you want brighter than painted; nothing uses it since contract 1.11 left dielectrics as painted |
| `albedo_floor` | 0 to 0.04: the mean a dielectric material is lifted to when its art is darker, by one gain for the whole texture. None by default (contract 1.14): use it only where the art is unreadably dark in game, and say why in `notes` |
| `ship_alpha` | `cutout`: ship exactly the cutout the sheet describes, alpha 255 on covered texels and 0 elsewhere. For a texture the game blends in the transparent pass that is really a cutout (cobwebs), which the tracer would otherwise draw as clear glass. For partial control per legend entry, use the `o` token |
| `emissive_nits` | absolute luminance in nits at `e1`. Required when any legend entry has `e`. Where the emitters take their colour from the art (no `emissive_kelvin`, `emissive_color` or `k`), it is the luminance they give on average: the build divides it by their mean base luminance (weighted by mask squared) for the pack, so a dark red flame is not dimmed by its colour, and the art's light and dark inside it stay (vs-rtx decision 0024) |
| `emissive_kelvin` or `emissive_color` | optional emitter colour for the whole texture: a blackbody temperature, or `r g b` in linear Rec.2020. One or the other. Without either, the texel's own colour is emitted, which is what a legend entry's `k` uses |
| `emissive_flicker` | optional, `<amplitude 0-1> <hz>` |
| `ior` | optional. All scalars are exported to the pack's `materials/generated.json` |
| `status` | `draft` or `done`. The build warns on `draft` |
| `notes` | what the texture depicts and any non-obvious decision. Required before `done` |

## `[legend]`

`<key> = <tokens>   # what it is`. The key is one character from `a-z A-Z 0-9`.

A token starting with `@` is a reference into the shared material library
(`materials/library/<category>.txt`, referenced as `@category.name`); it expands to that
entry's tokens, and tokens after it override. Entries should normally be a reference plus
this texture's `f` and `g`. The build warns about entries with no reference.

| Token | Range | Meaning |
| --- | --- | --- |
| `r` | 0-1, required | perceptual roughness |
| `m` | 0 or 1 | metalness. Intermediate values are legal and draw a warning |
| `e` | 0-1 | emissive mask, perceptual: emitted luminance is `e^2 x emissive_nits` |
| `t` | 0-1 | translucency (the tool writes the contract's inverted alpha for you). In the `glass` class any `t` marks a scattering texel (contract 1.10): a smooth interface over a body that takes the share alpha, and its value is how strongly what passes is filtered by the colour (0.15 lake ice, 0.9 resin) |
| `f` | 0-0.1 | flatten: pull each texel's luminance toward the mean of this legend entry's texels, keeping hue. 0 leaves the art untouched. At most 0.1 (contract 1.14): more erases the painted light and dark that give vanilla its contrast, and the build warns |
| `g` | 0.25-8 | gain on linear base colour, applied after `f`. Rarely needed: the build brings metals up to F0 range itself (one gain per texture, contract 1.13), so on a metal `g` only sets that entry's brightness relative to the texture's other metal entries |
| `a` | 0-1 | albedo target: the minimum mean linear reflectance for this entry's texels. If the art is darker, the entry is lifted to it (hue kept, saturation tempered). Normally comes from the library entry, not the sheet. Since contracts 1.11 and 1.13 it does not lift an entry on its own: the texture's dielectric texels rise together, by one gain, only when their mean is under 0.04, and its metal texels together, by one gain, until their mean reaches the metal entries' `a` (area weighted), the brightest 1% held at or under 1.0. The drawing always stays in proportion |
| `s` | 0-2 | saturation of the base colour, applied last. 1 leaves it alone; below 1 pulls toward grey. For art painted warmer or more colourful than the material can be (iron and steel painted brown). Use sparingly: the palette is the artist's |
| `o` | 0-1 | the alpha this entry's texels ship with, in place of vanilla's. For textures the game draws in the transparent pass: under the contract's glass rule 1 is an opaque surface, under 0.02 nothing, between is clear glass tinted by the base colour. `o1` is how ice was made solid. Leave it out everywhere else |
| `k` | 500-40000 | this entry's colour temperature in kelvin, for a texture whose emitters differ (a candle's flame and a lantern's on one sheet). The entry's base colour becomes its blackbody colour (linear Rec.709, brightest channel 0.9) and its mask is raised by 1/sqrt(that colour's luminance), so `e` keeps meaning `e^2 x emissive_nits`; the renderer emits a texel's base colour where the texture has no colour scalar of its own (contract, "Emission"). Not with a header `emissive_kelvin` or `emissive_color`, which would override it (an error). The build errors if the raised mask would pass 1: lower `e` and raise `emissive_nits` |
| `c` | three numbers, `c0.9,0.514,0.047` | this entry's colour, linear Rec.709 red, green and blue, the brightest at most 0.9: as `k`, for a colour no blackbody has (the oil lamp's amber, vs-rtx decision 0033). The entry's base colour becomes it and its mask is raised by 1/sqrt(its luminance), so `e` keeps meaning `e^2 x emissive_nits`. Not with `k`, nor with a header `emissive_kelvin` or `emissive_color` (errors) |

If any entry uses `f`, `g`, `s` or `k`, or an albedo lift applies, the build writes a de-lit base PNG into the pack as well.
If none does, the original base texture is used as it is.

Because `f` flattens toward the mean of the entry's own texels, split a material into
two entries when it has two distinct colours you want to keep apart (red and yellow
bricks), and keep it as one entry when the difference is only painted light.

## `[surface]`

Exactly `height` rows of `width` characters. Each character is a legend key, or `.`
for a texel with coverage below one half. No comments or blank lines between rows matter;
blank lines are ignored.

## `[height]`

Same dimensions. Digits `0`-`8`; `4` is the surface and each step is half a texel, so the
range is -2 to +2 texels as the contract defines. `.` for empty texels. Empty texels and,
with `tile = clamp`, the outside of the texture count as "same height as me", so cutout
edges and borders do not get an accidental bevel.

The normal for a texel comes from the height of its four neighbours (central
difference), so a step between two plateaus tilts the texels on both sides of it. That
is what makes a one-texel groove read as a groove.

## `[normal]` (optional)

Same dimensions. `.` means "derive from height" and is the default everywhere. An arrow
forces the facet to tilt by `tilt` degrees in that image direction:

```
q ^ e        up-left   up   up-right
< . >        left           right
z v c        down-left down down-right
```

A texel marked `^` faces the top of the image, so it lights up when the light comes
from above. Use it for gem facets, a deliberate one-texel bevel, chisel marks. Keep
arrows in coherent groups.

## What the build checks

Errors (no output written): grid size mismatch, unknown legend key, bad digits or
arrows, values out of range. Warnings: a metal mean that the brightest texels hold under F0 0.45, dielectric texels
brighter than 0.9, widespread intermediate metalness, normals clamped at 60 degrees,
translucency on a texture with no cutout texels and no `cutout`/`thin` class, emissive
texels without `emissive_nits`, a completely flat
height grid, a single finish across the whole texture, `draft` status, `TODO` left in the header.
