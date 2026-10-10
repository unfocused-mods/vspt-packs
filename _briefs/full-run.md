# Full run: every remaining Conquest texture (2026-10-10 onwards)

Read `D:\vspt-packs\_briefs\conquest-sample.md` first and follow all of it: the reading list, "No helper scripts",
"Variants of one block stay together", "Identical tiles", "Overlays, tinted textures and cutouts". This page adds
what the full run needs. Work in `D:\vspt-packs\conquest` from its root; do not run git; do not edit the library, the
tool or the submodule; touch only your list. Keep scratch files in a subfolder of your own in the scratchpad. Look
at every review image you produce, beside the original art, before you call a sheet done.

## Before your first texture

- 790 sheets are done under `materials/src/game/`. Find the nearest finished family to yours and read two or three of
  its sheets: a block of the same kind in another rock or species, or the same cut in another material. Match their
  legend shape, strength and header conventions unless your art says otherwise, and say why if it does.
- Run `python tools/vsmat/vsmat.py status <your folder>` and compare its list with yours.

## Family notes

| Family | Done examples to read | Notes |
| --- | --- | --- |
| `block/stone/rock/conquest/<rock>/sides` and `verticals` | granite, basalt, limestone, sandstone, andesite sides | `rock = <kind>`; @rock.body / @rock.top / @rock.fleck through `materials/library/rock-kinds.tbl`, strength from that table; @stone.crevice for drawn cracks, joints, pits; broad dark stain stays body. `verticals` are the same rock on vertical runs: same legend |
| `block/stone/cobblestone`, `drystone` | granite and basalt of each | stones @rock.body, joints @stone.crevice or hue-keyed @stone.mortar, lower; painted edge light stays colour |
| `block/stone/gravel` | granite, basalt | @soil.pebble mass, every pebble its own bump; a large distinct pebble its own entry; moss where drawn |
| `block/stone/sand/<rock>/sides`, `sandwavy` | none yet; read `materials/library/soil.txt` | @soil.sand body, @soil.sand-packed on crests the art draws; strength 0.5 to 0.7; wavy sets have ripple crests, the relief follows them |
| `block/stone/polishedrock*` | polishedrock/andesite set | @stone.polished-high face, @stone.polished-edge rim, strength 0.2, sheen kept in colour |
| other `block/stone/*` | drystone, cobblestone | judge the cut from the art |
| `block/soil/*` (rammed, flooring, farmland, clay, roofing, mudbrick, bony, peatpile) | fertility, forest, cob | `materials/library/soil.txt` and `clay.txt`; rammed earth @soil.packed-earth, farmland tilled soil with furrows low |
| `block/wood/bark`, `treetrunk`, `debarked` other species | oak, birch, pine, acacia, maple | same legends; vertical/ bark tiles are rotations: check and derive |
| `block/wood/planks` other species | oak, birch, pine | same legend; aged and very aged keep their dark paint (no lift) |
| other `block/wood/*` (door, barrel, crate, chair, shelf, fence, ladder, shingles, workbench, bucket, firewood, loosestick, quad) | planks, chest hardware in the vanilla sample (notes in planks sheets) | iron hardware is metal only where drawn as iron; leather is leather; one finish per metal body |
| `block/plant/leaves` other species | oak, birch | @plant.leaf translucent, @plant.stem opaque twigs, `tile = clamp`; split by what a texel is |
| `block/plant/flower`, `berrybush`, `crop`, `reeds`, `potted`, `grassroofing`, `mushroom`, other plants | tallgrass, grasscoverage | cutouts: alpha decides; petals, leaves, stems, fruit are different substances from `plant.txt`; pots are clay |
| `block/clay/daub/<colour>`, `brick/<colour>` | daub/brown, brick brown and blue | same legends per colour; mortar hue-keyed where lighter than the brick |
| `block/clay/*` vessels, pots, bowls, crocks, shingles, oven, bloomery, crucible | planks for method | fired clay @clay entries; glaze is its own finish only where drawn |
| `block/liquid` | none; read `materials/library/ice.txt`, `glass.txt` and the vanilla contract `docs/material-contract.md` on liquids and ice | water textures ship as painted with flat normals unless the art draws ripples; ice per the contract (glass class, `o` token); say what each texture is first |
| `block/metal` | none; `materials/library/metal.txt` | metals need no `g` (the build lifts them); one finish per body; rust and tarnish only where the texture is of a rusted thing |
| `block/hay`, `block/beehive`, `block/coal`, `block/devastation`, `block/spiderwebs`, `block/reed`, singles | judge from the art and the library | spiderwebs: `ship_alpha = cutout` as the vanilla pack does |
| `item/*`, `primitivesurvival/*` | the vanilla pack's item sheets are not available here; use the library | `--clamp`; items do not tile |

## Overlapping crops

Conquest's rock tile sets are often overlapping crops of one larger painting (phyllite sides 30 rows 20-31 equal sides 3
rows 0-11). Compare your tiles' pixels with their siblings for shifted matches, not only whole-tile matches. Where a
finished sheet already reads the same art, carry that reading for those texels and say so in the notes; your own art
decides the rest. Identical art gets identical materials.

## Split blocks

Some blocks are bigger than one batch (claystone has 128 tiles). The batch list says "part N of M". Part 1 sets the
legend and header and writes the reasons into its first sheet's notes; later parts read that sheet and match it.
Each tile is still read from its own art.

## Report

As the sample brief says: textures done, legend decisions, unsure places, library entries wanted, warnings left,
review images worth a look, and plainly how you made each grid.

## Pointing in masonry

Where a masonry tile (cobblestone, drystone, aged brick, stone brick, clay brick) paints pale pointing between the
stones, the pale lines are the joint: hue-keyed `@stone.mortar`, recessed at height 2. The dark band above a pale
line is the stone's shaded underside: stone, held at 4 beside the joint. A dark painted channel with no pale line
beside it is `@stone.crevice`. The six aged brick rubble drawings shared by granite, claystone and sandstone were
unified on this reading (2026-10-10).
