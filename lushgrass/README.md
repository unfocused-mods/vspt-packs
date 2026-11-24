# Lush Grass: PBR materials for VS Path Tracing

Relief, finish and translucency for every texture of [Lush Grass](https://mods.vintagestory.at/show/mod/81551)
1.0.0 by Gloo (modid `lushgrass`) under VS Path Tracing, authored texel by texel from the art. The result is an
ordinary mod, `lushgrasspbr`, built with the public material kit. It does nothing without the path tracer and is
harmless without it.

This project was made by the VS Path Tracing team to hand to the mod's author, who owns the art.

## Layout

| | |
| --- | --- |
| `mod/` | Lush Grass itself, unpacked: the textures the materials are made for. Not committed (git ignores it): unzip `lushgrass1.0.0.zip` from the Mod DB here, or make `mod` a junction to an unpacked copy |
| `materials/src/lushgrass/<path>.mat` | One sheet per texture: what each texel is made of (the authored source) |
| `materials/library/` | Named materials the sheets reference (`@plant.grass-blade`, `@plant.stem`, ...): the Conquest project's copy |
| `materials/preview/` | Review images and the browser viewer (built, not committed) |
| `pack/` | The `vspt-pack` project: `pack.json` and the built maps under `pack/textures/lushgrass/` |
| `tools/vsmat/` | The authoring tool (`vsmat.py`, Python 3 with Pillow) and the viewer page |
| `docs/` | The sheet format, the material contract, reference values, and the kit's guide |
| `vsmat.json` | Tells `vsmat` this folder is a pack workspace: the mod's assets are under `mod/assets`, the sheets' domain is `lushgrass` |

## Working on it

Needs Python 3 with Pillow (`pip install pillow`) and `vspt-pack.exe` from the material kit (in `tools/vspt-pack/`,
which git ignores; `build.ps1` also finds the Conquest project's copy in `../conquest/tools/vspt-pack/`).

```
python tools/vsmat/vsmat.py status                 39 textures, all done
python tools/vsmat/vsmat.py inspect block/grass/normal/normal1
python tools/vsmat/vsmat.py build block/grass/normal/normal1
python tools/vsmat/vsmat.py build --all
pwsh build.ps1 [-Zip] [-Game <game folder>] [-Mod <Lush Grass folder or zip>]
                                                   all sheets, then the mod (and its zip): pack/build/
vspt-pack check lushgrass1.0.0.zip pack/build/lushgrasspbr_0.1.0.zip --game <game folder>
                                                   check the zip as the game loads it, after Lush Grass
```

## How Lush Grass draws, and why the pack applies

Read from the mod's DLL (decompiled, not run):

- A Harmony postfix on `TopsoilTesselator.Tesselate` appends the tufts, sprouts and roots into the chunk's own mesh
  pools, pass `OpaqueNoCull`, so they are part of the chunk meshes the path tracer traces.
- Each texture goes into the block atlas with `GetOrInsertTexture` under its own name (`lushgrass:block/grass/normal/normal1`
  and so on), the way vanilla's berry bushes insert theirs, so the path tracer names them and a pack keyed by
  `lushgrass:block/...` applies.
- Tufts and sprouts carry the soil block's climate colour map: their pale olive-grey art (the palette of vanilla's
  `grasscoverage/normal-top`, not vanilla tall grass's neutral grey) is the multiplier for the same tint as the grass
  under them. Roots are drawn with colour map 0: their ochre art is their colour.
- `grasstuft.json` samples only rows 0-15 of a tuft texture, `sprout.json` only rows 16-31, `roots.json` all of it.

## How the textures were read

| Family | Textures | Legend | Height |
| --- | --- | --- | --- |
| Overhang tufts | `grass/{normal,sparse,verysparse,forestfloor}/*` (18) | `d` `@plant.grass-dead`: the clump's shaded heart at the root, the dark gaps between blade bases, many blades deep; `g` `@plant.grass-blade`: blade bodies; `t` `@plant.grass-tip`: the free end of each blade | heart 3, blades 4, pale front blades 5 where they cross the heart, 4 where they hang free |
| Top sprouts | `sprout/{grass,forestfloor,forestfloor_sparse}/*` (13) | the same three entries | the same reading the right way up: the root rows are the heart |
| Hanging roots | `roots/{normal,verysparse,forestfloor}/*` (8) | `r` `@plant.stem`, one finish, opaque | strands 4 along their length; dark joins and the shaded edge of a thick root 3; the middle of a root three or more texels wide 5 |

These are vanilla's grass family entries, translucency and `normal_strength` (0.55; 0.8 for the roots, near vanilla's
herb root): the tufts are meant to sit with the vanilla grass they hang from. Height follows blades, gaps and roots,
never the brightness of single texels. Cards are pictures, so every sheet is `tile = clamp`. No sheet flattens or
lifts the art: the base colour is Lush Grass's own picture.

Identical art has identical grids: `sprout/forestfloor/sprout1-5` are the `sprout/grass` pictures (identical RGBA),
`roots/verysparse/root_small1` is `roots/normal/root_small1`, and `sprout/grass/sprout1` is
`grass/verysparse/verysparse1` turned 180 degrees, so its grids are that sheet's turned with it.

## Keeping the pack with the art

A map applies only to the exact picture it was made for. When a Lush Grass texture is repainted, its maps are dropped
by the renderer until they are rebuilt: re-run `vsmat build` for it (the sheet usually still fits; check the review
image) and build the pack again. New textures need new sheets.
