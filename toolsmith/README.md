# Toolsmith: PBR materials for VS Path Tracing

Relief and finish for Toolsmith 1.2.19 by Jon (modid `toolsmith`) under VS
Path Tracing, authored from the art. The result is an ordinary mod, `toolsmithpbr`, built with the public material
kit. It does nothing without the path tracer and is harmless without it.

## How Toolsmith textures its tools, and what that means for materials

Toolsmith builds each tool's model at run time from its parts: the head, the handle, the binding and the grip. Each
part is a shape (`shapes/item/parts/...`) whose faces name texture codes (`#wood`, `#metal`, `#bone`, `#grip`,
`#material`). The mod fills those codes per tool from item attributes and its part configs
(`config/toolsmith/parts/*.json`). Almost every code resolves to a vanilla texture:

| Part | Texture | Materials from |
| --- | --- | --- |
| Tool heads | the vanilla tool's own textures (`game:block/metal/...`, `game:item/tool/...`, the stones and bones) | VSPT: Materials |
| Bindings and grips | vanilla cloth, leather, rawhide and twine (`gripTextureOverride`, e.g. `game:block/cloth/linen/diamond1`) | VSPT: Materials |
| Stick, bone and crude handles | vanilla wood and bone | VSPT: Materials |
| Regular and fine handles | `toolsmith:block/tools/tool<wood>`, 13 woods | **this pack** |
| Treated handles | the handle wood with `toolsmith:block/overlays/darker` or `lighter` blended on | the handle wood's maps (below) |
| The workbench | vanilla lead plate, oak, aged wood and shelf, plus `toolsmith:block/workbench-crafting-mat` and `workbench-reforge-mat` | VSPT: Materials, and **this pack** for the two mats |
| The bench's slot markers | `toolsmith:block/workbenchslots/*` | **this pack** |
| The grindstone | vanilla polished rock | VSPT: Materials |

VS Path Tracing finds maps by the texture's name in the atlas, whatever model draws it. So the generated tools need
no special handling: a map named for the texture applies to every part drawn with it. The only textures that need
maps of their own are the 21 Toolsmith ships itself. The maps for a Toolsmith texture go at
`assets/toolsmith/materials/textures/<path>_n.png` and `_m.png`, the path being the texture's own under `textures/`.

A treated handle is a composite atlas entry: the wood, with the treatment's tint blended on. Both tints are under
half alpha in every texel. VS Path Tracing applies an overlay's maps only where it covers a texel at half alpha or
more, so it takes these tints as colour only and the handle wood's maps apply. The two overlays are listed in
`materials/src/skip.txt` for that reason.

## Layout

| | |
| --- | --- |
| `mod/` | Toolsmith itself, unpacked: the textures the materials are made for. Not committed (git ignores it): unzip `toolsmith_1.2.19.zip` from the Mod DB here, or make `mod` a junction to an unpacked copy |
| `materials/src/toolsmith/<path>.mat` | One sheet per texture: what each texel is made of (the authored source) |
| `materials/library/` | Named materials the sheets reference (`@wood.plank-worn`, `@misc.leather`, ...) |
| `materials/preview/` | Review images (built, not committed) |
| `pack/` | The `vspt-pack` project: `pack.json` and the built maps under `pack/textures/toolsmith/` |
| `tools/vsmat/` | The authoring tool (`vsmat.py`, Python 3 with Pillow) |
| `docs/` | The sheet format, the material contract, reference values, and the kit's guide |
| `vsmat.json` | Tells `vsmat` this folder is a pack workspace: Toolsmith's assets are under `mod/assets`, the domain is `toolsmith` |

## Working on it

Needs Python 3 with Pillow and `vspt-pack.exe` from the material kit (in `tools/vspt-pack/`, which git ignores;
`build.ps1` also finds the Conquest project's copy in `../conquest/tools/vspt-pack/`).

```
python tools/vsmat/vsmat.py status                 19 done, 2 skipped
python tools/vsmat/vsmat.py build --all
pwsh build.ps1 [-Zip] [-Game <game folder>] [-Mod <Toolsmith folder or zip>]
vspt-pack check toolsmith_1.2.19.zip pack/build/toolsmithpbr_0.1.0.zip --game <game folder>
```

## How the textures were read

| Textures | Reading |
| --- | --- |
| `block/tools/tool<wood>`, 12 woods | Recolours of vanilla's `item/tool/handle` (`tooloak` is that texture pixel for pixel; the others correlate 0.993 or better), so each sheet is vanilla's handle sheet from VSPT: Materials with the grids unchanged: hand-polished worn plank, low grain shaded, bright grain a touch smoother, `normal_strength` 0.45. The base colour is each wood's own art |
| `block/tools/toolebony` | Vanilla's `block/wood/debarked/mahogany` pixel for pixel. It keeps that sheet's grids, with mahogany's five height steps folded into the handles' three, and takes the other handles' polished finish, so every handle feels alike |
| `block/workbench-crafting-mat` | A dark brown leather mat (only the top-left 38x21 is drawn): `@misc.leather` with a fine grain, the darkest mottle a crease and the lightest a worn high spot, and round the edge a stitched hem, the thread sunk in its holes and the hem a rolled edge |
| `block/workbench-reforge-mat` | A grey woven cloth pad, read like vanilla's basic cloth (`@misc.cloth` in three height tiers: gutters and the dashed seams low, the weave body, the crests raised and a little smoother) |
| `block/workbenchslots/*`, 4 | Pure white marker strokes: flat matte chalk-white (`@misc.pigment-on-rock`, gain 0.85 to keep them under the 0.9 ceiling). No relief, so the build warns that they are flat; that is intended |

## Keeping the pack with the art

A map applies only to the exact picture it was made for. When Toolsmith repaints a texture, the renderer drops its
maps until they are rebuilt: re-run `vsmat build` for it (check the review image) and build the pack again. New
textures need new sheets. Textures the compatibility patches bring in from other mods are those mods' own.
