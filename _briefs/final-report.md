# Conquest VS Edition PBR pack: full run complete (2026-10-10)

Every one of the 8,295 Conquest textures that is not on the skip list has a hand-authored sheet, `status = done`,
committed in `D:\vspt-packs\conquest` (HEAD eb337512; 3011b5ea was the last batch). The pack was rebuilt from a clean checkout
and installed as `conquestpbr` into the test install's Mods folder (`D:\Games\vs-rtx-1.22.7\data\Mods\conquestpbr`).
Join or rejoin a world to load it; the fork's `.vspt materials` command says what was read.

## Numbers

| | |
| --- | --- |
| Textures authored | 8,295 (the 8,331 count included the skip list) |
| Batches | 412 lists; 395 run (the rest emptied by regrouping) |
| Redone on Opus | batches 67, 71 (sample), 272 (20 sheets), 273 (20 sheets); 69 fixed on Opus |
| Corrective passes on the same agent | about 30, each one rule broken and put right |
| Final build | 8,293 of 8,295 sheets built without errors from a clean checkout of 3011b5ea; the two, fruittree/orange/blossom and largeblossom, had 14 and 21 covered texels with no height and are fixed, committed (eb337512) and the pack was reinstalled from the main checkout at 22:03 so the installed copy carries them |
| Kit problems at install | 436, all in the four known classes below (48 GIF, 122 interlaced, 66 low-bit, 200 size) |

## What the kit and the reader could not take (nothing to do with the sheets)

| Class | Count | What |
| --- | --- | --- |
| GIF files named `.png` | 48 | `block/stone/rock/conquest/halite/sides/2-16`, `block/liquid/lava`, `lava2`; the game decodes by content, the kit's PngReader does not |
| Adam7-interlaced PNGs | 122 | suevite, scoria and andesite sides, ebony vertical bark, some soil |
| 4-bit palette PNGs | 66 | `block/stone/plaster/plain` (50), `block/soil/bony` (16) |
| Size mismatch, kit origin precedence | 200 | Conquest's 64x64 textures that shadow a 32x32 vanilla name (tall grass, flower petal and stem cards, small berry bush cards, fruit tree cards): the kit resolves a `--with` mod texture to the vanilla file and compares against its size |

All of these go to the png-lowbit and release sessions. The first three are reader limits; the fourth is a bug in
`vspt-pack`'s texture-origin precedence (`ModMaterialCheck` / `MaterialPackBuilder`).

## Decisions worth knowing (the sheets' notes carry the reasons)

- Masonry pointing rule (written into `full-run.md`): pale pointing is hue-keyed `@stone.mortar` recessed at 2, the
  dark band above it is the stone's shaded underside held at 4, a dark channel with no pale line is `@stone.crevice`.
- Daub: brown's drawings carry across the colours for the cracked and wattle sets (the "wattle" tiles draw no withies);
  the normal sets vary by colour (ash, browngolden, brownlight, brownweathered, tan one painting; blue, green, yellow
  share ten of ash's tiles and have fifteen of their own; orange its own). Brown/cracked 6, 11, 15, 16, 20, 21 and 24
  each keep one lone crack speck that every recolour drops: the agent's write to the committed brown sheets was refused
  by the permission system, so those seven texels stand (prepared fix in scratchpad `s322/fixbrown.py`).
- Clay vessels: fired vessels are one `@clay.fired` body (no glaze drawn on the plain colourways), raw colourways
  `@clay.raw`, glazed designs `@clay.glazed` with bare clay only where drawn in a clay hue; form in the height only.
- Clay shingles: two drawings (pantiles: black, red, tan, cream; ribbed flat pans: fire, gray, orange, brown) plus the
  fish-scale blue and red; ridge and top pieces unified across colours on the fireclay reading.
- Leaf, flower, fern, reed and berry cards: one finish per substance (leaf, stem, petal tiers by drawn facets, berry
  bodies with the drawn glint raised), split texel by texel; identical art carries identical grids (checked by pixel).
- Ice: vanilla's glass scheme (`class = opaque`, `o1`, `emissive_nits = 0.001`) but no gain on the glacier and packed
  ice because Conquest's ice art is already darker than vanilla's 0.48 target; lake ice takes `g0.83`. The glacier
  verticals draw no fractures and carry flat heights. If the glacier reads too dark or too flat in game, a gain on the
  body and bubbly entries, or a fine speck grain, is a one-line change per sheet.
- Still water ships as painted, `class = liquid`, one `@misc.liquid-surface` finish, flat.
- Metals: one finish per body, no `g`; copper sheets and anvils carry the "metal mean F0" warning because the artist's
  mottle holds the build's single gain down; lantern rings come out bright on dark metals and dark on gold by the same
  one-gain rule.
- Soil roughness tiers: the sample fertility soils tier roughness by crumb height, later soils use one finish; both read
  fine, unify if one convention is wanted.
- Charcoal, firewood front10 and side10 are pixel-identical and share one reading; coke and lignite are one finish.
- The compost tiles (primitivesurvival and farmland) read a 4x4 near-black square at x14-17, y14-17 as raised crumb; it
  is probably a planting hole and could be recessed in all four sheets.
- Art defect: `polishedrock-old/full/limestone7.png` texel (18,28) has alpha 125, so the maps carry a hole there.
- Bookkeeping: aged brick peridotite's pale pointing is entered as `@stone.crevice` (same r0.95 as mortar, no render
  difference); the stone brick peridotite sheets use `@stone.mortar`.
- The currant flower cards have 13 to 35 texels per card whose height tier is the opposite of their drawn light; the
  coordinates are in the 290 agent's scratch `flower_final.json`. Cosmetic.

## Library entries the agents wanted

| Entry | Used meanwhile |
| --- | --- |
| a dusty crack in glass for obsidian fissures | `@stone.crevice` |
| a soil crack entry | `@stone.crevice` |
| loose straw or hay | `@plant.kindling` |
| `@plant.needle`, `@plant.cone` | `@plant.leaf`, `@plant.stem r0.8` |
| `@plant.rind-sunlit` / `-shaded`, a leathery fruit skin (pomegranate), a satin smooth fruit (mango, pear) | `@plant.rind`, `@plant.pod r0.5`, `@plant.berry r0.45` |
| a stamen or anther entry, a floating-leaf entry | `@plant.seed-head`, `@plant.leaf-waxy` |
| `@food.rot`, granular salt, upholstery cloth, a food-residue crust | `@wood.rotten`, `@stone.halite-face`, `@cloth.wool`, `@food.crust` |
| blackened or forged iron with a lower albedo, a paper edge, a solder seam | `@metal.worked a0.2`, `@misc.paper`, `@metal.cast` |
| a shake or split-shingle wood entry, twig bark, a treenail, cork, sawdust | `@wood.raw`, `@wood.bark`, `@wood.end-grain`, `@wood.raw`, `@wood.rotten` |
| a label (paper with a painted picture), lamp oil, a raw-clay vessel entry, a plain coal body | `@misc.paper`, `@misc.liquid-surface`, `@clay.raw`, `@misc.charcoal` |
| a still-water finish | `@misc.liquid-surface` |

Tool want: a `round_columns` / `round_rows` option with a period, for tiles that hold two cylinders (the quartered log
bundles put the lean in the height profile instead). `vsmat status` reports "0 done" for some folders (path-format
quirk; the sheets are fine).

## Interruption

The Sonnet weekly usage limit stopped all eight running agents once mid-run; after the reset each was resumed from its
transcript with its on-disk state and finished.

## Where things are

- Sheets: `D:\vspt-packs\conquest\materials\src\game\**\*.mat`; maps under `pack/textures/`; reviews under `materials/preview/`.
- Coordinator log: `D:\vspt-packs\_briefs\progress.md` (every batch, decision and want, in order).
- Viewer: `D:\vspt-packs\conquest\materials\preview\viewer\index.html` (regenerated over all 8,295 sheets at the end).

# Follow-up, same evening: every open item above is closed (2026-10-10, 23:40)

Chris: "tackle all of those. Delegate to opus subagents." Six Opus agents, each reviewed; results committed, the pack
rebuilt from a clean checkout of 25f0c1bc (8,295 of 8,295, no errors, no stale committed maps) and reinstalled as
`conquestpbr` at 23:36: **"No problems."** 8,295 normal maps, 8,295 surface maps, 454 path traced base colours. The
test install also runs vs-rtx main 563572e7e since 23:05 (engine, mod, native), so the game's own reader takes the same
files the kit now takes. Join or rejoin a world to load both.

| Item | Done | Where |
| --- | --- | --- |
| Size mismatches (200) | `MaterialPackBuilder.Size` sized every texture from the game's file before looking at `--with`; now the last `--with` mod that ships the path wins, as in game load order. 200 to 0. | vs-rtx main 6406f9db4 (merge f91153872); kit 1.0.1 noted for the release claim |
| GIF, interlaced, low-bit (236) | PngReader reads every PNG colour type at 1 to 16 bits, plain and Adam7, honours the tRNS colour key, and decodes GIF87a/89a by signature through a new `GifReader`. 304 tests; all 17,924 Conquest and vanilla pictures match Pillow byte for byte. 236 to 0. | vs-rtx main c2da50447 to 1818f6385; `png-lowbit`'s commit taken in; both claims released |
| Skips | Unchanged: `environment/` and `unknown` only. | |
| Brown daub specks | The seven lone texels are body; brown's grids equal ash's. | conquest 8fd42e88 |
| Compost hole | Not in the art (lit crumbs over ordinary crumbs); notes corrected, grids untouched. | 8fd42e88 |
| Currant tier swaps | 48 raised, 13 lowered, 5 to the ordinary tier, 2 left; then 44 dark folds lowered where they sat above their blossom's mid petals. Card 5 follows cards 2 and 4. | 8fd42e88, 25f0c1bc |
| Soil roughness | The reference soils' tiered convention applied to the 34 one-finish soils (farmland medium and very low, packed and dry packed dirt, bony); finishes only. | 8fd42e88 |
| Glacier ice | Measured: Conquest glacier art 0.31, packed 0.22 linear albedo against vanilla's built 0.50 and 0.60. Glacier `g1.47` (to 0.48), packed `g2.07` (to 0.45, the most that keeps the brightest 1 % under 0.9), one gain per block on every entry. Glacier walls were the only flat ice faces: 57 to 74 single-texel pits from the art's dark specks, strength 0.3. | conquest 265eabc2 |
| Library | Ten entries added (`@soil.crack`, `@stone.obsidian-fissure`, `@plant.needle` t0.3, `@plant.cone`, `@food.rot`, `@food.salt`, `@food.residue`, `@metal.blackened`, `@misc.coal`, `@wood.cork`), 167 sheets moved, no grid touched. The one visible change: crate nails and chest fittings keep their painted dark instead of lifting to grey metal. Fifteen wants declined with reasons (progress.md). | conquest 85f3e78e |
| Tool | `round_columns = <deg> [x<N> \| period <texels>] [offset <texels>]`, old path byte-identical; `status` and friends accept any folder spelling; `selftest`. The 155 quad log bundle sides moved from a height-grid lean to `10 x2`. | conquest 078d0794, 398ad565 |

What to look for in game: glacier ice should read as pale grey-teal beside snow with a gloss on top and side walls that
shimmer rather than mirror the land; packed ice slightly darker, not pale granite. Crate nails are matte black now.
Still open: the glacier and packed ice tops' bodies are flat apart from their cracks (the walls' method carries over if
wanted); mango and pear fruit could move to `@food.peel` and raw jugs to `@clay.raw-packed`; Conquest's
`block/liquid/water*` could join skip.txt as vanilla's water does; vs-rtx's skill copy of vsmat has neither tool change.
