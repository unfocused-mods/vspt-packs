# Conquest VS Edition: PBR materials for VS Path Tracing

Relief, finish and glow for every Conquest texture under VS Path Tracing, authored texel by texel from the art.
The result is an ordinary mod, `conquestpbr`, built with the public material kit. It does nothing without the path
tracer and is harmless without it.

This repository was started by the VS Path Tracing team and is meant to be handed to the Conquest team, who own
the art and would publish the pack.

## Layout

| | |
| --- | --- |
| `conquest/` | Conquest VS Edition itself, as a git submodule: the textures the materials are made for |
| `materials/src/game/<path>.mat` | One sheet per texture: what each texel is made of (the authored source) |
| `materials/library/` | Named materials the sheets reference (`@stone.rough`, `@metal.polished`, ...) |
| `materials/src/skip.txt` | Textures that are not lit surfaces and get no maps |
| `materials/preview/` | Review images and the browser viewer (built, not committed) |
| `pack/` | The `vspt-pack` project: `pack.json` and the built maps under `pack/textures/game/` |
| `pack/rules/game/` | Hand-written rule files the kit copies as they are: `glacier-ice.json` says every `block/liquid/ice/glacier*` texture is not a light (below, 0.1.3) |
| `tools/vsmat/` | The authoring tool (`vsmat.py`, Python 3 with Pillow) and the viewer page |
| `docs/` | The sheet format, the material contract, reference values, and the kit's guide |
| `vsmat.json` | Tells `vsmat` this folder is a pack workspace: where the assets are and where the maps go |

## Working on it

Needs Python 3 with Pillow (`pip install pillow`), git, and `vspt-pack.exe` from the material kit (put it in
`tools/vspt-pack/`, which git ignores, or on your PATH).

```
git submodule update --init                       the Conquest textures
python tools/vsmat/vsmat.py status block/stone     what is done, to do and skipped under a folder
python tools/vsmat/vsmat.py inspect block/stone/rock/granite1
python tools/vsmat/vsmat.py init block/stone/rock/granite1 --height detail
                                                  scaffold its sheet in materials/src/game/
python tools/vsmat/vsmat.py build block/stone/rock/granite1
                                                  compile the sheet: _n, _m, a de-lit base if needed, a review image
python tools/vsmat/vsmat.py build --all
python tools/vsmat/vsmat.py viewer block/stone    the browser viewer for a folder (serve materials/preview/viewer)
tools/vspt-pack/vspt-pack.exe build pack --with conquest
                                                  build and check the mod: pack/build/conquestpbr/
                                                  (--with: Conquest's own textures count, not only the game's)
pwsh build.ps1 [-Zip]                             all sheets, then the mod (and its zip for the Mod DB)
```

Read [docs/sheet-format.md](docs/sheet-format.md) for what a sheet says and
[docs/authoring.md](docs/authoring.md) for how to decide what a texel is. The rules the maps have to meet are the
material contract, [docs/material-contract.md](docs/material-contract.md).

## How a build maps to the kit

`vsmat build` writes, for `block/stone/rock/granite1`:

| File under `pack/textures/game/` | What |
| --- | --- |
| `block/stone/rock/granite1_n.png` | normal map, height in alpha (the renderer's own format; the kit copies it as it is) |
| `block/stone/rock/granite1_m.png` | roughness, metalness, emissive mask, opacity |
| `block/stone/rock/granite1.tracedalbedo.png` | only when the sheet changes the base colour (de-lighting, a lifted metal) |
| `block/stone/rock/granite1.material.json` | only when the sheet has scalars (glow in nits, a colour temperature) |

`vspt-pack build pack` turns that into the mod's `assets/game/materials/...` and checks it.

## Keeping the pack with the art

A map applies only to the exact picture it was made for. When a Conquest texture is repainted, its maps are
dropped by the renderer until they are rebuilt: re-run `vsmat build` for it (the sheet usually still fits; check the
review image) and build the pack again. New textures need new sheets.

## Changes

- 0.1.1 (2026-10-13): lamps give vanilla's light (vspt-issues#14): lanterns at vanilla's lantern flame values for VS Path Tracing's enlarged flame, candles, chandeliers, torches, bowl lamps and the paper lantern sized from Conquest's own shapes; vsmat has vs-rtx's `k` token and art-luminance rule.
- 0.1.2 (2026-10-13): lanterns 1.3 times vanilla's flame (Conquest's lattice covers a quarter of each pane); torches and torch holders lowered to vanilla's light that leaves the torch (they were about 1.65 times it).
- 0.1.3 (2026-11-24): glacier ice is never a light: one rule, `pack/rules/game/glacier-ice.json`, gives every `block/liquid/ice/glacier*` texture 0.001 nits, vanilla's `glacier1-4` included, which Conquest's meltable glacier ice draws through its wildcard, so the pack no longer leans on VSPT: Materials for them. Bowl lamps follow vanilla's oil lamp as it is now (VS Path Tracing decision 0033): 2,360 lm in its amber, from 121 lm; vsmat has vs-rtx's `c` token.
