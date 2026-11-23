# Authoring vs-rtx material maps by hand

You are working as a pixel artist with a physically based eye. Each vanilla texture is a
small painting (usually 32x32). Your job is to look at it, understand what it depicts, and
decide for every texel what that spot is made of and which way it faces. The output is two
companion PNGs per texture, defined by the contract in `docs/material-contract.md`. Read that
document once per session before authoring; it is short and everything here leans on it.

This is deliberately manual. The textures are tiny, the judgement is the whole value, and a
procedural converter cannot tell a dark mineral fleck from a crack, or rust from shadow.
So do not write scripts that generate sheets for many textures at once. Helper tooling that
shows you the art or compiles your decisions is fine; tooling that makes the decisions is
the thing this project chose not to do.


## Pack workspaces

`vsmat` also runs inside a pack workspace: a repository for one texture pack's materials, with the mod as a
submodule, made by `pwsh scripts/new-pack-repo.ps1` (docs/material-packs.md, "Authoring a pack with vsmat"). There
the tool is `tools/vsmat/vsmat.py`, textures come from the mod's assets, sheets live in the workspace's
`materials/src/<domain>/`, the references are under `docs/`, and `build` writes the kit's layout under `pack/`.
Everything in this skill applies there unchanged, except the paths.

## The look you are serving

Chunky unfiltered texels under smooth modern lighting (think the 2023 System Shock
remake). Every texel is one flat facet with one finish. Two consequences for you:

- **Think in forms, not in noise.** A highlight will step across the surface texel by texel
  as the player moves a torch. If neighbouring texels have unrelated normals or finishes,
  that reads as glitter or static. If they follow the forms the artist drew (a brick's
  bevel, a plank's grain, a rivet, a rust patch), it reads as a lit object.
- **The light is no longer in the paint.** Vanilla art has shading painted in. The tracer
  adds real shading, so painted shadow has to move out of the colour and into height.

## Tool

`python tools/vsmat/vsmat.py <command>` (needs Pillow; reads
game assets from `VS_RTX_TEST`, default `D:\Games\vs-rtx-1.22.7`). The vanilla art is under
`<VS_RTX_TEST>/game/assets/{survival,game,creative}/textures/`; there is no need to search
the disk for it. If you read pixels yourself, read them from there: the copy under
`materials/pack/` is the de-lit base a previous build wrote, not the artist's original.

| Command | Use |
| --- | --- |
| `status [folder] [-n N]` | progress, and the next textures with no sheet |
| `context <texture>` | which blocks, items and shapes use it, with `blockmaterial`, sounds, render pass, glow, reflective cues |
| `inspect <texture> [--clusters N]` | colour clusters, a texel grid, a luminance grid, and an upscaled preview PNG to open with Read |
| `init <texture> [--clusters N] [--height luma\|detail] [--surface height] [--clamp]` | scaffold the sheet. `--height luma` drafts relief from luminance; `--height detail` from fine detail only (luminance minus its local mean, three even tiers, wraps at the edges). `--surface height` keys the legend by height tier instead of colour cluster. `--band LO-HI` (default 2-6 for luma) clamps the luma draft, e.g. `--band 3-5` for shallow grain. `--force` overwrites an existing sheet |
| `build <texture>` | compile the sheet to `_n.png` and `_m.png`, validate, and render a review image |
| `build --all` | rebuild everything, write the pack's `materials/generated.json` from sheet scalars, exit non-zero on errors |
| `drawings <folder> [-v]` | group a folder's textures into distinct DRAWINGS: vanilla recolours one painting per rock type, so 195 cobblestone files are about 9 paintings |
| `clone <master>` | reuse a finished, reviewed master sheet's grids for every recolour of the same drawing in its folder (verified by luminance correlation and identical coverage), each with its own rock kind's finish |
| `library [filter]` | list the shared material library, with how many sheets use each entry |
| `viewer [folder]` | rebuild and generate the interactive before/after viewer (see "Showing your work") |
| `selftest` | check the tool itself: every spelling of a folder (`/` or `\`, trailing slash, `./`, the `materials/src/<domain>/` or built-maps path, absolute) counts the same in `status`, and the header forms parse |

A texture is named by its path under `textures/` without extension, for example
`block/stone/rock/granite1`.

What you author is a **sheet**: `materials/src/game/<texture>.mat`, a text file with a
legend of materials and per-texel character grids. It is the source of truth. The built
maps in `materials/pack/` are committed alongside it, so the renderer can use the pack
without rebuilding; commit a sheet and its maps together. `materials/preview/` is scratch
and git-ignored. The repo is private: derived textures may be committed, never published.
The format is in [references/sheet-format.md](references/sheet-format.md); read it before
your first sheet.

## The material ledger

Several agents author in parallel. `materials/ledger/README.md` is the rulebook; read it
before your first texture. In short:

- **Claim first.** Create `materials/ledger/claims/<slug>.md` from the template for the
  folder or family you are taking, after checking nobody else has it. Keep its progress
  table current, and fill in "Result" when you finish.
- **Use the library.** `materials/library/<category>.txt` holds named finishes. A legend
  entry references one, `a = @stone.rough f0.3   # granite body`, rather than restating
  numbers, so every rough rock in the game shares one value and can be retuned in one
  place. `vsmat.py library` lists them. Add a line when you meet a finish the library
  lacks; propose changes to existing values in your claim instead of editing them.
- **Do not run git.** The coordinator commits.

## Workflow for one texture

1. **Pick.** `status <folder>`, within your claim. Work a family at a time (all granite
   variants, all tarnished metals), because siblings share library entries and you will
   reuse your own reasoning. Run `vsmat.py library` to see what already exists;
   [references/material-values.md](references/material-values.md) has starting ranges
   for finishes the library does not have yet.
2. **Find out what it is.** `context <texture>`. The file name and folder say a lot; the
   block's `blockmaterial`, walk and place sounds, render pass, `glow`, `lightHsv` and
   `reflectiveMode` say more. A texture named `plate` under `metal/` that is used by a
   block with `blockmaterial: "Metal"` and a metallic place sound is not ambiguous.
3. **Look at it.** The preview image is the primary evidence; `inspect`'s grids and any
   statistics are support for what you see, never a substitute. (A Sonnet agent once
   decided from luminance statistics that a brick texture was "noisy rock", because 32x32
   masonry does look like noise statistically, and then invented a brick grid; the
   picture showed the real stones plainly.) `inspect <texture>`, then open the preview PNG with Read. The left
   half is the texture, the right half is 2x2 tiled so you can see how it repeats. Use
   the colour grid to see where each colour family sits, and the luminance grid to see
   the painted light. Try `--clusters 4` to see the big shapes and `--clusters 16` for
   detail. Put into words what you see: "mortar lines every 8 texels, bricks with a
   lighter top edge and darker bottom edge, a few chipped corners".
4. **Scaffold.** `init <texture>`, with as few clusters as separate the *materials*
   (often 3 to 8). Use `--height luma` only when dark mostly means deep (see below).
5. **Write the legend.** One entry per distinct finish, each an `@library` reference
   plus this texture's `f` and `g`, with a comment saying what it depicts here. Most
   textures are one to four materials. Several clusters of the same material can share
   a reference or use neighbouring ones (see "Variation").
6. **Edit the surface grid** where colour clustering disagrees with what you see: a
   rivet that was split across two clusters, a stray texel of "rust" in the middle of
   clean metal. Regions should be coherent shapes.
7. **Author the height grid.** Digits 0-8, 4 is the surface, each step is half a texel.
   Normals are derived from it. This is where the form goes.
8. **Build and look.** `build <texture>`, then open the review PNG with Read. Go through
   the checklist below. Fix and rebuild until you would be happy to defend every panel.
   Expect two or three rounds; a first draft that needs no changes is rare.
9. **Finish.** Fill in `notes` (what it is, anything non-obvious you decided), set
   `status = done`, and update the progress table in your claim.

Textures that are not lit surfaces (GUI, icons, sky, particles, tint lookups) get a line
in `materials/src/skip.txt` with a reason, not a sheet. If you cannot tell what a
texture is even after `context`, leave `status = draft`, say why in `notes`, and move on.

## Judgement

### What is this texel made of?

Decide from the depiction, using colour only as evidence. Roughness is how blurry a
reflection in it would be; start from the table in `references/material-values.md`.

**Metalness is the decision with the largest visual consequence, so be strict.** A texel
is metal only if it depicts bare, clean metal: a polished ingot, a fresh plate, a blade
edge, gold trim. Rust, patina, tarnish, verdigris, paint, soot and dirt are all
dielectric coatings, so they are `m0` even on an iron block. A heavily tarnished metal
is a fairly smooth dark dielectric (`r0.5` to `r0.65`), and it looks right that way.
Metal belongs to shapes (the whole plate, the rivet heads, the worn edge), never to a
scatter of light-coloured texels. If the review's metal panel looks like salt and
pepper, it is wrong.

**A change of hue is a change of substance.** Before applying a recipe to a metal
texture, look for patches whose *hue* differs from the body, not just their brightness:
red-brown blotches on grey iron are rust, green or olive patches on copper and bronze
are verdigris or patina, dull dark patches on silver are tarnish. Those texels are a
coating: their own legend entry, `m0`, no `g` (a coating keeps the artist's colour as
its diffuse colour), rougher, and marked by hand as the coherent patches the art draws.
Two round-two batches got this wrong by treating a whole face as one bare metal, which
turned rust into bright salmon-pink metal. Pick `g` for the metal from the metal texels
only, after the coating texels are out of that legend entry. The `s` token is for a
metal whose own body is painted too warm, never for hiding a coating.

Bare metal is bright. Its base colour is its reflection colour (F0), which sits between
0.5 and 1.0 linear, while vanilla metal textures are painted as dark diffuse surfaces.
For metal legend entries, raise `g` (gain) until the build stops warning. Keep `f` low
(see "Keep the artist's texture"): the mottle on a metal plate is the artist's texture
and becomes variation in the reflection colour, which is exactly what worked metal
looks like. Typical: `@metal.worked g3 f0.2`.

### Keep the artist's texture

The base colour is the pixel art. De-lighting removes *lighting*, and only lighting: a
highlight along a top edge, shading that darkens toward a seam, AO in a corner, a cast
shadow, a painted glow or specular glint. It does not remove the mottle, speckle,
grain and colour variation that make the surface look like something. A sheet whose
base colour panel is smoother than the original has lost the texture the player knows,
and no normal map brings it back.

So `f` (flatten) is at most 0.1 (contract 1.14; the build warns above it), and 0 is a fine
default. Even a bevel's highlight row or the shade beside a plank seam keeps its paint: when
those were flattened to one tone (up to 0.85) for the height step to bring back as real light,
aged ashlar kept 77% of vanilla's contrast and cracked ashlar 64%, and Chris called it the same
loss as the washed-out wood. The relief adds to the painted light; it does not replace it.
Compare the review's base colour panel with the original preview every time.

### Every texture needs texels

The commonest failure is a sheet that is physically defensible and visually dead: one
legend entry, a height grid of all 4s, a uniform lilac normal panel. Lit, it looks
exactly like the base colour with a smooth gradient over it, because no texel differs
from its neighbour in anything but colour. The entire look of this project is that each
texel is a facet with its own tilt and finish, and a highlight steps across them. A
uniform sheet has nothing to step across. If your review's lit panels look like the
base colour panel, the sheet is not finished, however sound the reasoning was.

So think about relief at two scales, and author both:

- **Form** is what the artist drew as shapes: mortar lines, plank gaps, a bevel, a rivet,
  a crack. It gets clear height steps and plateaus (the next section).
- **Grain** is the texel-scale surface of the material itself, and nearly everything has
  it: rock is crystalline and fractured, soil is crumbs, bark is ridged, sawn wood has
  raised grain, hammered metal is dished, cloth is woven. Grain is low relief, within
  one step either side of the local form height (3-4-5 on a flat face), and it follows
  the *grains the art shows*: each visible crystal, pebble, crumb or fibre is a small
  plateau of one to four texels, slightly above or below its neighbours, so each one
  becomes a facet tilted its own way. Use `normal_strength` to set how strong it reads:
  about 1.0 for rough rock, bark and soil, 0.5 for planks and brick, 0.3 for worked metal
  and smooth stone. For grainy materials, `init --height luma` is a reasonable first
  draft of the grain even where dark is pigment, because the grains are what the
  luminance pattern draws; then clean it by hand into small plateaus, clamp it to the
  3-5 band, and lay the form on top.

Grain is **dense**: it covers the whole surface, because the whole surface is made of
the material. Every texel of a rough face belongs to some small plateau, and a row of
the height grid reads like `43345533434435433343533334534335`, not like a field of 4s
with an occasional island. A flat field with a few hand-drawn patches is the second
commonest failure: the patches show up as big arbitrary chunks and everything between
them is still dead. Do not invent shapes the art does not show. The art's own
luminance pattern is the map of the grain; your job is to clean it, not replace it.

**Match the scale and strength of the grain to the material.** This is the other way to
get it wrong: the metal plates were first flat, then so lumpy the user rejected them
again. Relief drafted from raw luminance follows everything in the art, including soft
broad mottle, and broad mottle turned into height makes bumps several texels wide: a
plate looks dented, and the same large lumps repeating on every block make the tiling
obvious. Ask what the real surface is like:

| Surface | Draft from | `normal_strength` |
| --- | --- | --- |
| Loose and lumpy: soil, gravel, rough rock, bark, embers | `--height luma` (broad and fine relief are both real) | 0.8-1.0 |
| Even but textured: planks, brick faces, sawn stone, cloth, leather | `--height detail`, plus hand-authored form | 0.4-0.6 |
| Smooth and manufactured: sheet metal, plate, glazed ceramic, polished stone, wax | `--height detail` | 0.15-0.25 |

On the smooth end the facets should be a fine, even shimmer inside one coherent
highlight: sweep a low light across the viewer at 3x tiling, and the highlight must
stay one shape, with no patches of the tile darker or lumpier than others and nothing
that lets you count the repeats. Subtle and consistent beats dramatic. The broad mottle
is not lost: it stays in the base colour, where the artist put it.

Tie finish to the same structure. A good, simple pattern: the body finish on the low
and middle texels, and a slightly smoother (or rougher) sibling finish on the raised
tops, where things get worn or catch the light. Then relief and roughness agree, and
the highlight breaks up in a way that looks like the material.

The reference for all of this is the soil batch: open
`materials/src/game/block/soil/fertmedium.mat` and its review image before your first
texture. Low `f`, dense art-derived grain at `normal_strength` 0.9, a second finish on
the raised crumbs.

Grain is not noise. Noise is relief unrelated to the picture: random per-texel values,
single-texel spikes two steps high, a roughness panel like static. Grain follows what
is drawn, stays shallow, and leaves a surface that reads as one material from two
metres and as individual facets from half a metre. Only truly smooth things get a flat
grid: glass, still liquid, polished gems, paper. Even those should vary in roughness.

The same applies to finish. One roughness value across a whole texture is almost never
right; two to four related finishes following visible structure is normal. And features
must be spread the way the art spreads them: a dozen "glossy flecks" clumped in one
corner of a tiling texture is a visible repeat every block.

### Albedo: keep vanilla's darks

Contract rule 6, as of 1.14. The build handles it; you should know what it does.

- **A dielectric keeps its art exactly as painted**, however dark. Vanilla's dark texels (the
  crevices between planks, the shadowed crumbs of soil) are occlusion a flat face cannot produce, and
  most of what makes vanilla's wood, soil and stone look rich. Until 1.14 a texture darker than 0.04
  on average was lifted to it; that lifted basalt, bookshelves and clay bricks up to 2x past vanilla.
- `albedo_floor = X` in a header still lifts a texture whose dielectric mean is under X, by ONE pure
  gain for all of it. Per legend entry it lifted the dark seams of very aged planks fourfold on their
  own and flattened them (Chris, 2026-09-27).
- **Library `a` targets do not lift dielectrics any more.** Until 2026-09-27 every legend entry rose to
  its library target and every texel to 0.04, with the slope held at 0.8 or more; together they
  lifted medium soil from 0.048 to 0.12, painted crate wood from 0.045 to 0.40, very-aged trunks
  threefold, and the saturation tempering that goes with a big lift drained them (Chris: "bright and
  dry", "washed out and pale"). `a` still applies to metals.
- **Metals keep their art too** (contract 1.13): all metal texels of a texture are scaled by one gain until their
  mean reaches the library target (about 0.52). Painted dark metal stays dark. `g` on a metal entry now only sets
  its brightness relative to the texture's other metal entries; leave it out unless two metals share a texture.
- **One finish per metal body.** Every texel of the body is `m1` with one roughness (the fine `sheet`/`sheet-bright`
  tiers are fine). Grime, seams, tarnish tones and hammer marks the artist painted are darker base colour on the same
  metal: never `@metal.grime`, `@metal.tarnish` or `@metal.polished` patches cut out of the body by colour. A second
  finish needs its own visible structure: another material (wood, leather, paint, a gem), or rust whose colour says
  rust. Patches read as spots of different shine, worst where a model (hopper, chute, anvil) samples only part of
  the texture.
- `soft_floor = K` in a sheet's header lifts each entry to `max(mean, 0.04 + K x mean)` instead, for
  a family you want brighter than painted. Nothing uses it now.
- A texture's normals always average straight up: the build removes any whole-face lean.
- Textures the game composites over a host (ores, damage, moss, resin) need `overlay = true`
  in the header; opaque climate-tinted textures (grass coverage) need `tinted = true`.
- Check the result in the review's base colour panel against the vanilla PNG: the same texture, not a
  paler one.

Do not brighten things for taste.

### Very pale and very dark art

The build warns when dielectric base colour exceeds 0.9 linear (snow, chalk, frost, milky
crystal, white cloth). Flatten cannot fix that, since it pulls toward the texels' own
bright mean; use a gain below 1 (`g0.85`) on those entries so the whole material comes
down evenly and the texture is preserved. Very dark art is usually right as it is (soot,
oxide, wet soil) apart from the floor handled above: do not brighten a dielectric just
because it is dark.

**Never clear the ceiling warning with `s`.** A dark but saturated painting (a blue coral, a
red banner, a purple gem) lifted to a target three times its mean pushes its dominant channel
over 0.9, and desaturating until the warning stops takes the artist's colour with it: the
coral batch turned lavender-blue corals grey this way across 119 sheets before review caught
it. The warning means the lift is too big, so lift less: lower the entry's `a` (a coral under
water is legitimately 0.15, not 0.3), then `g` below 1 if a texel still clips, then a
per-sheet `a` for that one texture. `s` is only for painted lighting you are removing on
purpose, never for the ceiling. Compare the review's base colour panel against the vanilla
PNG: same hue, same saturation, on an overcast day.

### Whole-texture painted shading

Some painted light is not local: it runs across the whole texture. The clearest case
is a log: the bark art is dark at the left and right edge columns and light down the
centre (oak's column means run from 30 to 115), which is the artist faking a round
trunk on a cube. It is not a furrow, not a ridge and not a darker substance. Check for
it before anything else on logs, posts, pipes, barrels and the like: `inspect`, then
look at the 2x2 tiling for dark bands at the seams, or compare the column (or row) means
of the luminance grid.

Treat it in three steps. Remove it from the base colour with the header's
`delight_columns` (or `delight_rows`). Draft relief and finishes from what is left, with
`init --detrend columns`, so the edge columns are not mistaken for deep furrows. And put
the roundness back as real shading with `round_columns = 25`, a cylinder in the normals
that responds to where the light actually is. The first bark batch missed this and
turned the cylinder shading into one giant ridge per tile.

A tile with several logs side by side (the quad log bundles hold two per tile) takes a
period: `round_columns = 10 x2 offset -0.5`, one cylinder per log with its seams on the
joints (see the header table in the sheet format). Do not build the roundness into the
height grid as a 3-4-5 profile under the relief: it steps the normals in bands, and the
relief stops being readable on its own. Where the painted rim shading stays in the
colour (no `delight_columns`), keep the lean gentler than a de-lit log's, about 10 rather
than 15 to 25, or the light is counted twice.

### Height: what does dark mean here?

For every dark region, decide which of three things it is:

| Dark because | Example | Do |
| --- | --- | --- |
| it is deeper and the artist shaded it | mortar lines, cracks, gaps between planks, pits, the underside of a bevel | lower the height; keep the colour (`f` 0.1 at most) |
| it is a darker substance | biotite flecks in granite, a knot's pigment, a stain, soot, ore | height unchanged; maybe a different roughness |
| it is a painted cast shadow or AO | the dark strip under a shelf or rim | height unchanged where flat; keep the colour |

And the mirror image for light regions: a raised, caught-the-light edge, a paler
substance, or a painted highlight. Painted specular highlights on metal and gems should
be flattened away: the tracer will put the highlight where the light actually is.

`--height luma` fills the grid from luminance as a starting point. It is right for
texture-wide relief like cobble, bark or rough soil, and wrong wherever case two
dominates. Always edit it afterwards: remove single-texel spikes, make sure raised
forms have flat tops (a brick face is a plateau at 5, not a dome), and keep the
range modest. Most surfaces live within 3 to 5; joints and cracks reach 2; only
strongly sculpted things (rivets, studs, carved relief) use 6 or more. If the build
warns about clamped normals, the steps are too steep.

The table above is about *form*: a dark mineral fleck is not a pit, so it gets no form
step. It still takes part in the surface's grain (previous section), like every other
texel of a rough material.

Use the optional `[normal]` grid for the few cases height expresses badly: a one-texel
bevel that should catch light from one side, or facets on a gem or crystal, where you
want deliberate, large, coherent tilts.

### Variation

Real surfaces are not uniform, and per-texel variation is what makes this look work, but
it must be structured. Within one material keep roughness within about +-0.1, tied to
something visible: wear paths smoother, pits and end grain rougher, polished high points
smoother. Random variation is glitter; reserve it for things that do glitter (ore
crystals, quartz, snow, wet gravel), and even there keep it sparse.

### Tiling

Most block textures tile. Check the 2x2 panels: a height or material feature that stops
at the edge produces a visible seam in every wall. Keep `tile = wrap` so normals are
derived across the edge; set `tile = clamp` for textures that do not repeat (items,
entity skins, door and chest fronts).

### Other channels

- **Emissive (`e`)**: see "Emitters and HDR" below. `context` shows `glow` and `lightHsv`
  when the block is meant to be lit.
- **Translucency (`t`)**: thin things light passes through: leaves (`t0.5`), petals,
  paper, thin cloth, lantern paper. Only meaningful for cutout and thin classes. Not
  glass or ice.
- **The transparent pass is clear glass, whatever `class` says.** The tracer takes glass from
  the block's render pass: every texel with alpha between 0.02 and 0.999 is a clear, smooth,
  thin pane, and its alpha is only a tint on light passing straight through. Your `class`,
  `ior`, roughness and normals on those texels are not read. Right for windows; wrong for
  anything vanilla blends to show its own colour, which then looks missing: lake and glacier
  ice did (vanilla alpha 0.58 and 0.70). Two ways out. Ship alpha 1 with the legend token `o1`,
  and it is an ordinary opaque surface (glacier ice). Or keep vanilla's alpha and give the texels
  translucency (`t0.5`) in a `glass` sheet: that makes them scattering texels (contract 1.9), a shiny
  interface over a body that takes the share alpha, an even lit sheet you can partly see through
  (lake ice). The interface is bent by `_n`, so `normal_strength` is how much the ice distorts, and
  the value of `t` is how strongly what passes is filtered by the colour (0.15 ice, 0.9 resin). Treat
  vanilla's partial alpha in that pass as translucency meant by the artist, not as a mistake: resin,
  crystals and salts are scattering texels with `o` (the body's share) and `t` chosen for the material. Do not mix
  opaque and clear texels to fake translucency: it reads as noise. `context` shows the render
  pass; `inspect` shows the alpha.
- **Cutouts**: texels with alpha below half are `.` in every grid and are ignored. Give
  the covered texels near the edge the same material as their neighbours.
- **Class**: leave it out unless the render pass default in the contract is wrong for
  this texture.
- **Entity and item textures** are unwrapped atlases: regions belong to different body
  parts or parts of a tool, and do not tile. Work region by region (a tool head is
  metal, its handle is wood), use `tile = clamp`, and keep height subtle, because
  neighbouring regions in the image are not neighbours on the model.
- **Overlay textures** (`block/overlay/**`, decals, cracks): give them materials only
  where they are a new surface (moss, snow, frost, writing in gold). Stains and tints
  leave the material underneath alone, per the contract's composite rules.

### Emitters and HDR

The renderer is HDR from the first ray (`docs/hdr.md`): light is in absolute nits and is
only mapped to the display at the very end. The map files are unaffected (8-bit is
plenty for reflectance and per-texel data), but emitters are, and they are where HDR
shows most, so they deserve care.

- Mark only texels that depict the light source itself: the flame, the ember core, the
  lamp glass, molten metal, glowing runes. The warm glow the artist painted *around* a
  flame is the vanilla renderer faking light transport. Leave it `e0` and flatten it
  (`f`); the tracer will produce the real glow, on the real surroundings.
- `e` is perceptual: emitted luminance is `e` squared times `emissive_nits`. So `e1.0`
  is the peak, `e0.7` is half, `e0.3` is about a tenth, `e0.1` a hundredth. Use that
  range: a flame has a blinding core and a dim outer edge, an ember bed has bright
  cracks in dull red crust. A flat `e1` everywhere wastes what HDR gives you.
- Set `emissive_nits` in the header as a real luminance, from the table in
  `references/material-values.md`. These are large numbers, and that is correct: a
  flame at 10,000 nits next to a wall at 30 is what makes a torch look like a torch.
- Set `emissive_kelvin` for anything that glows because it is hot (flame, embers, lava,
  heated metal). It replaces the texel colour with a blackbody colour that can be more
  saturated than sRGB allows, and the `e` mask alone shapes the emitter. Leave it out
  when the pixel art's own colours matter (stained lantern glass, glowworms, magical
  runes), or give `emissive_color` for a specific wide-gamut colour.
- Where the emitters keep the art's colours (no `emissive_kelvin`, `emissive_color` or `k`),
  `emissive_nits` is the luminance they give on average: the build divides it by their mean
  base luminance, so a dark red flame is not dimmed by being painted dark red (vs-rtx
  decision 0024; `sheet-format.md`). Read the figure as what the flame emits.
- A texture holding flames of different temperatures (a candle's and a lantern's) gives each
  legend entry its own `k<kelvin>` instead of a header `emissive_kelvin`; `e` keeps meaning
  `e^2 x emissive_nits` (`sheet-format.md`).
- Set `emissive_flicker = <amplitude> <hz>` for live flames (`0.15 8` for a torch,
  gentler for candles and lanterns), none for steady glows.
- The texel's base colour still matters with `emissive_kelvin`: it is what the surface
  looks like when it is lit by something else, or when the block is unlit.

### Lamps give vanilla's light

A Conquest lamp gives the light its vanilla counterpart gives, placed and (where the renderer
allows) held: Chris, 2026-10-13, "I want to modify the conquest materials so they act like
vanilla for lamps, lanterns, etc. Not treat them differently" (vspt-issues#14). Conquest's
shapes often draw a lamp's flame from a texture of its own and at another size, so copying
vanilla's `emissive_nits` is not enough. For each lamp:

1. Find vanilla's sheet for the same kind of object and take its reading: the same entry kind
   (art-coloured, or a `k` entry as vanilla's candle sheet uses), kelvin, flicker and reference
   level.
2. Find which texels Conquest's shape samples for the flame (its faces' UVs, in sixteenths of
   the texture: two texels a sixteenth on a 32 px texture) and which faces glow.
3. Count the light both ways: pi x the sum over emitting faces of area x the emitted luminance
   of the texels each face samples (the renderer's own count for its emitter list), and set
   `emissive_nits` so Conquest's lamp gives vanilla's figure. Where a flame box is one texel a
   face, give its texels one entry, uniform as vanilla's lantern and candle texels are: tiers
   on a five-face box only raise the peak luminance for the same light.

The vanilla figures, from the vs-rtx pack (2026-10-13; the oil lamp 2026-11-24):

| Lamp | Vanilla | Light | Conquest's sheet |
| --- | --- | --- | --- |
| Lantern, large and small | `block/candle` texel (1,1), `e0.73 k3400` at 674,000: 359,000 nits on the flame box enlarged 2.4 times by the renderer (0.0216 m2) | 24,400 lm placed, 31,300 held | `block/metal/lantern/<metal>_1`: `e0.73 k3400` at 876,000, 1.3 times vanilla (Chris, in game), for the metal lattice Conquest hangs over 26 % of each pane: 31,600 lm placed, 40,600 held. VS Path Tracing finds a lantern's flame wherever it is drawn and enlarges it as vanilla's (decision 0023, round 6) |
| Candle, chandelier | `block/candle` texels (0,0) and (0,1), 8,450 nits at 1,900 K (`k`) on the 0.4 x 0.5 x 0.4 sixteenths box | about 100 lm a flame | `block/candle`, `block/metal/chandelier/chandelier`: `e0.5 k1900` at 33,800 |
| Torch, placed and in a holder | `block/wood/torch/flammable-lit`, art-coloured, 21,300 nits, flicker 0.15 8 | 19,400 lm counted over 0.64 m2 of glowing faces, but only 8,600 leave the torch: its strings wrap the bundle and hide 56 % of it | `block/metal/torchholder/aged` 65,500 and `brass` 65,900: Conquest's stacked cells hide only a quarter of themselves, so these give vanilla's 8,600 lm of exposed light (8,300 in the filled holder). Count the light that leaves a shape, not every face, where faces hide one another |
| Oil lamp | `block/fire`'s own lamp texels (28..31 x 28..31), onto which VS Path Tracing moves the clay lamp's flame (vs-rtx decision 0033): `e0.3317 c0.9,0.514,0.047` at 1,000,000, 110,000 nits in the amber of vanilla's drawing, flicker 0.1 6, reference level 11, on the 0.5 x 1 x 0.3 sixteenths flame | 2,360 lm (2026-10-15; 121 before) | the bowl lamps (`block/clay/bowl/*`, `*-raw`): the four flame texels one entry, `e0.4478 c0.9,0.514,0.047` at 1,000,000, 200,000 nits on a 0.4 sixteenths cube's six faces. Conquest's own oil lamp (`claylamp-*`) draws its flame from `block/fire` too, so VS Path Tracing moves it onto vanilla's texels; its flame is twice as tall, so it gives about twice vanilla's light (decision 0033), which a pack cannot change without authoring `block/fire` |
| Paper lantern | `block/metal/paperlantern_on`, art-coloured, 1,500 nits | 550 nits over a cube face | 925: Conquest's art marks more of the face as paper, and paler |

Costs to know. A lamp in a hand is sized by the renderer from the glow flag on its glowing
area, not from these figures: a Conquest torch held asks vanilla's 10,000 lm and gives about
41,000 counted, against vanilla's 24,000, because its glowing area is smaller and less of it is hidden. A lantern is the
exception: the renderer recognises its flame and sizes the hand's ask by it, so a held Conquest
lantern gives vanilla's 31,300 lm.

## Showing your work

`vsmat.py viewer` builds `materials/preview/viewer/` with every sheet. Start the
`material-viewer` server from `.claude/launch.json` with the browser pane's
preview tool, then navigate to `http://localhost:8765/#<texture>` to put a specific
texture in front of the user, for example `#block/stone/rock/granite1`. Rerun `viewer`
after changing sheets; reloading the page picks up the new data.

The viewer lights the texture per screen pixel with a movable light (the pointer), so
it shows the real look: facets that step, light that does not. It has a before/after
split against the unmodified vanilla texture, toggles for each layer (de-lit base,
normals, roughness, metalness, emission), single-channel views, tiling, light type and
height, exposure, and a readout of the texel under the pointer with the legend entry
that produced it. It works in nits with one display mapping, like the renderer, but the
browser canvas is SDR: it shows relative brightness honestly, not real HDR output.

Use it for yourself as a second review after the static review image (sweep the light
at a low height: grazing light is where problems show), and use it whenever the user
asks to see results: open the texture, say in a sentence or two what you decided and
what to look at, and take a screenshot if they are not watching the pane.

## Recoloured families: trace once, clone

Vanilla paints one drawing and recolours it per rock type. `stone/rock` variant N is the
same noise painting for most of the 26 rocks; 195 cobblestone files are about 9 paintings;
238 sand files about 17. The relief and the layout of materials belong to the DRAWING;
the finish belongs to the ROCK. So:

1. `vsmat.py drawings <folder> -v` lists the distinct drawings and suggests a master for
   each (the granite recolour when there is one).
2. Author each master by hand, fully, to the usual standard: this is where all the care
   goes, because every mistake is multiplied by twenty. Give the header `rock = granite`
   (the master's own rock) and write the stone's legend entries by ROLE, not by name:
   `@rock.body` (the stone itself), `@rock.top` (its worn, raised or smoother parts),
   `@rock.fleck` (glossy grains, only where drawn). These resolve through
   `materials/library/rock-kinds.tbl` to the finish that rock got in `stone/rock`, so a slate
   cobble gets slate's cleavage sheen and an obsidian one stays glassy. Everything that is
   not the stone (mortar, gaps, moss, dirt) keeps its ordinary `@library` entry. Choose
   `normal_strength` for the CUT (cobbles are strongly relieved whatever the rock).
3. Build, review, set `status = done`. Then `vsmat.py clone <master>`: it finds the
   recolours of that drawing in the master's folder (same size, identical coverage,
   luminance correlation 0.85 or more), copies the grids, sets each one's `rock`, builds it,
   and records `cloned_from` in the sheet. It refuses an unfinished master and never
   touches a texture that already has a sheet.
4. Open the review images of several clones, above all the unusual rocks (obsidian, halite,
   chalk, the marbles, meteorite-iron, sulfur). A clone is only as right as the role mapping:
   if a rock looks wrong in this cut, fix that one sheet by hand (it is an ordinary sheet)
   and say so in your claim. Meteorite-iron can carry rust its master does not have: check
   its hue every time.
5. Some cuts do NOT take the rock's natural finish: sand is matte whatever it was ground
   from, and polished stone has the finish of the polish. Write those masters with ordinary
   `@library` entries (no `@rock` roles) and clone with `--same-finish`, which says out loud
   that every recolour gets the master's exact finish.
6. Textures `drawings` lists alone (one-off paintings, such as halite's own cobble) are
   authored individually.

Cloning is not the bulk generation this skill forbids: nothing is decided by the script.
You decided everything on the master by looking; the script only recognises the same
painting in another colour.

## Review checklist

Open the review PNG after every build. It shows the base colour as it will ship, three
lit renders, and each channel. Ask:

1. **Lit from the upper left**: does it look like the object, lit? Are the forms you
   described in step 3 visible as forms?
2. **Both grazing lights**: this is where mistakes show. Static or sparkle means
   incoherent normals or roughness. A lit panel that is nearly black means the base
   colour is too dark or a metal has no gain. Forms that look inverted (mortar bulging
   out) mean the height is upside down.
3. **Base colour panel**: if you used `f` or `g`, is the palette still the artist's? It
   should look like the original on an overcast day, not like a different texture.
4. **Roughness and metal panels**: coherent regions that match what you see in the art.
5. **Height and normal panels**: clear plateaus and steps for form, shallow small
   plateaus for grain. The normal panel should show gentle, varied tints across a rough
   material and stronger colour at form edges. A uniform lilac panel means no facets:
   not finished, unless the surface is glass, liquid or similar.
6. **Form versus painting**: lay the height panel beside the base colour panel. Every
   boundary in the height panel must fall on a boundary the artist painted: stone edges
   on painted stone edges, seams on painted seams. A height boundary that cuts across a
   painted shape is wrong, and a regular module (even bricks, even planks, a rivet grid)
   laid over irregular art is always wrong. Trace what is drawn; never impose a pattern.
7. **Lit versus base**: the lit panels must not look like the base colour panel with a
   gradient on it. If they do, the texture has no texels; add grain and finish variation.
8. **The 2x2 tiling**: no seams, no feature that makes the repetition more obvious than
   it is in the original.
9. **Siblings**: numbered variants and the same material in other folders use the same
   legend values unless they really differ.

Treat build warnings as questions to answer, not noise to suppress. Errors must be fixed.

## Working in volume

There are several thousand textures. Pace matters, but consistency matters more, since a
wall of mixed granite variants must look like one material.

- Do the first texture of a family carefully, get the library entries right, then apply
  the same legend to its siblings and spend the time on their grids and heights. Copying
  a legend between siblings is expected. Copying grids is wrong, because the texels differ.
- Prioritise what players see most: `block/stone`, `block/soil`, `block/wood`,
  `block/plant`, `block/metal`, then the rest of `block/`, then `item/`, then `entity/`.
- Do not mark a sheet done without opening its review image. A sheet that builds is
  not the same as a sheet that looks right.
- At the end of a session, rebuild the viewer, fill in your claim's "Result", and report:
  what was completed (`status` numbers), which library entries you added or want changed,
  and anything left as `draft` with the reason.
