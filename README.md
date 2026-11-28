# vspt-packs

PBR material packs for VS Path Tracing (vspt), the hardware path tracer for Vintage Story, together with the notes
on how they were made.

| Folder | What |
| --- | --- |
| `conquest/` | The Conquest VS Edition pack: one authored sheet per texture, the shared material library, the authoring tool `vsmat`, the built maps and the `vspt-pack` project. Its own [README](conquest/README.md) explains the layout and how to work on it |
| `lushgrass/` | The Lush Grass pack (`lushgrasspbr`): a sheet for each of the mod's 39 tuft, sprout and root textures, read as vanilla's grass family, built the same way. Its [README](lushgrass/README.md) says where to put the mod and how the textures were read |
| `toolsmith/` | The Toolsmith pack (`toolsmithpbr`): sheets for the 19 textures Toolsmith ships for its handles and workbench; its tool parts otherwise draw vanilla textures, which VSPT: Materials covers. Its [README](toolsmith/README.md) explains how Toolsmith textures its generated tools and how the textures were read |
| `_briefs/` | How the Conquest pack was authored: the briefs the authoring agents followed, the batch lists, the coordinator's log of every batch and decision, and the final report |
| `tools/` | Where `vspt-pack.exe` from the public material kit goes (binaries are not committed) |

Review images and the browser viewer are built, not committed (`materials/preview/`); inside `conquest/`,
`python tools/vsmat/vsmat.py build --all` and `vsmat.py viewer` regenerate them.

The Conquest textures themselves belong to the Conquest Reforged team and come in as a git submodule
(`conquest/conquest`, from their repository); clone with `--recurse-submodules`.

Releases carry the built mod zip; players put it in their Mods folder beside Conquest VS Edition and vspt.
