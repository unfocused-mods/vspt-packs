# Brief: Conquest VS Edition, the first hand-authored sample (2026-10-09)

## What this is

Conquest VS Edition is a texture pack for Vintage Story (realistic, detailed 32x32 art, every tile its own
painting). We are making its PBR material pack for VS Path Tracing, in the repository `D:\vspt-packs\conquest`,
exactly the way the path tracer's own vanilla materials were made: **one sheet per texture, authored by hand, by
looking at the art and deciding per texel what it is and which way it faces.** No scripted recipes, no copying a
sheet from one texture to another, no "good enough" legends. Chris: "Do not take shortcuts."

This round is a sample across the common blocks (soil, trees, stone, clay), so Chris can judge the look in game
before the rest of the 8,331 textures. Quality is what matters; the batch is small on purpose.

## Where and how

Work in `D:\vspt-packs\conquest`, from its root. Run every command from there (the tool finds the workspace by
the `vsmat.json` in it). Do not run git. Do not edit anything under `conquest/` (the mod, a submodule), under
`tools/`, or `materials/library/` (if a texture needs a material the library lacks, say so in your report and use
the closest entry with overrides for now). Do not touch sheets outside your list: other agents have the rest.

Read, in this order, before the first texture:
1. `docs/authoring.md`: the whole method. Everything in it applies here; only the paths differ (the tool is
   `tools/vsmat/vsmat.py`, references are under `docs/`).
2. `docs/sheet-format.md`: what a sheet says.
3. `docs/material-values.md`: roughness and finish by material.
4. `materials/src/game/block/stone/rock/conquest/andesite/sides/1.mat`: the one sheet done so far, for the shape of
   a finished sheet and its notes.

The tool:

```
python tools/vsmat/vsmat.py inspect <texture>            the palette, luminance and colour grid
python tools/vsmat/vsmat.py context <texture>            what in the game uses it (Conquest patches vanilla, so often nothing: judge from the art and the folder)
python tools/vsmat/vsmat.py init <texture> [--height detail|luma] [--surface height] [--clamp] [--overlay]
python tools/vsmat/vsmat.py build <texture>              compiles; writes the review image under materials/preview/
```

`<texture>` is the path under `conquest/assets/game/textures/`, without `.png`: `block/soil/forest/1`.

## Rules that matter most here (contract 1.14; the authoring guide has the rest)

- **Keep the art.** Flatten `f` is at most 0.1, and 0 is a fine default. Never lift, brighten or desaturate a
  dielectric for taste: the base colour panel of the review must look like the original. Chris has rejected
  washed-out, low-contrast results three times over; the painted light and dark are the texture.
- **Relief from the art, dense and at the material's scale.** Soils and bark strong (0.7 to 1.0), rock 0.5 to
  1.0 by kind (see `materials/library/rock-kinds.tbl`), planks and worked surfaces fine and subtle (0.2 to 0.4).
  Height tiers must follow what is drawn (crumbs, grain, cracks, mortar lines), never invented blobs. Tiling
  faces use `tile = wrap`; a texture that does not repeat (an end grain that is its own thing, a tool) `--clamp`.
- **Finishes follow structure, not brightness.** One finish per body; a second finish needs its own visible
  structure (mortar against stone, moss on bark, a mineral grain, bare wood where bark is gone). Never cut a
  "bright" or "dark" patch out of a body by colour and give it another roughness or metalness.
- **Reference the library.** Every legend entry is `@category.name` plus overrides (`@stone.rough`,
  `@soil.damp`, `@wood.bark`). Rock: put `rock = <kind>` in the header and use `@rock.body`, `@rock.top`,
  `@rock.fleck`, which resolve through `materials/library/rock-kinds.tbl` so a rock looks the same in every cut.
- **Metals and glow** are rare in this sample; if a texture has them, the guide says how (metals need no `g`
  now; glow needs `emissive_nits`).
- **Every sheet ends `status = done`** with real `notes`: what the texture depicts, what each legend entry is,
  the one or two non-obvious decisions (why that strength, why that split). Written for the Conquest team, who
  will maintain these.

## No helper scripts

`init` is the only scaffold. Do not write Python (or anything else) that classifies texels by a threshold, derives
heights from luminance percentiles, or finds masks by hue, and then keep its output. That is a scripted recipe with
extra steps, and it is what Chris ruled out. The `[surface]` and `[height]` grids are yours to read and edit, texel
by texel where the draft is wrong: the review image and the original art are how you check them. A finish is
assigned to a texel because you can see what that texel is (a joint, a grain, a pebble, moss), never because of
where it sits relative to something else or which luminance band it falls in. Look at every review image you
produce, and at the original art beside it, before you call a sheet done.

## Variants of one block stay together

Every variant of a block (its numbered tiles, its sides and tops, its cracked and plain faces) is authored in the same
batch, to one legend, one `normal_strength` and one set of header options, so the block is consistent face to face.
Each tile is still read from its own art: its cracks, grains, pebbles and litter are its own. When some tiles of your
block already have sheets (the first sample), read them first and match their legend and strength exactly; if you
find they were wrong, say so in your report rather than diverging quietly. When a block's variants are split across
two agents, the same applies: the first agent's sheets, or the sample's, set the legend.

## Identical tiles

Conquest's tile sets repeat pictures under different names (granite's 17 to 20 are pixel-identical to 9 to 12, and
25 to 28 to 13 to 16). Before authoring a tile, compare its pixels with its siblings' (the PNG bytes differ; the
pixels do not). Where one of yours is identical to a tile that already has a sheet, match that sheet's reading
exactly and say so in the notes; where two of yours are identical, read the art once and give both the same
grids. Identical art gets identical materials.

## Overlays, tinted textures and cutouts

- Grass coverage (`block/plant/grasscoverage/**`) is drawn over the soil's top and tinted by climate at run time:
  `init --overlay`, and `tinted = true` in the header. Only the blades and tufts are grass (`@plant.grass` entries);
  the soil shows through where the art is transparent.
- Forest overlays (`block/soil/forest/forestoverlay*`) are composited over forest soil: `init --overlay`.
- Tall grass, flowers and leaves are cutouts: alpha decides what is there. Translucency from the library's plant
  entries; `--clamp` where the picture does not repeat.

## Per texture

1. `inspect`, look at the PNG itself (Read the file as an image), `context`.
2. Decide what it is and how it is built: substances, what is recessed, what is raised, what is painted light.
3. `init` with the options that fit; then edit the legend and, where the draft's tiers do not match the drawing,
   the height grid. Set `normal_strength`, `tile`, and the header options.
4. `build`. Read the review image. Check: base colour panel against the original (same picture, not paler); the
   lit panels show the structure you meant and nothing you did not draw; roughness and metal panels show one
   body with fine structure, no blotches.
5. Fix and rebuild until it is right. No warnings left that you cannot justify in the notes.

Budget your effort by texture: a plain soil may take one pass; a bark with lichen, a cracked rock, a plank with
nails take several. Do not stop early "for economy": a sheet left half-done costs more to re-brief than to
finish. Finish your whole list.

## Report

At the end, for the coordinator (not for Chris): the list of textures done; for each family, the legend
decisions (which library entries, strengths, splits) in a few lines; textures where you were unsure and why; any
library entry you wanted and did not have; warnings you left and why. Name the review images worth a look.
