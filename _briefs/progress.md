# Conquest full run: progress (coordinator's log)

Batches are `lists/<id>.txt` (412, from `batches.py`, run 2026-10-10 after 784 sheets). Each agent gets
`full-run.md` plus its list. Review one or two review images per batch, commit by file, launch the next id. Rule-based
splits get an Opus check pass; wholesale threshold batches are redone on Opus. Keep about 8 agents running.

| Batch ids | State | Notes |
| --- | --- | --- |
| 1-178, 182-227, 229-273, 275-322, 324, 326, 328, 330, 332, 334 | launched 2026-10-10 | committed: 1-178, 182-227, 229-358, 360-380 even, 382-398, 400-412 (67, 71 redone and 69 fixed on Opus). Running: none; all 412 batches committed |
| none | all launched (the odd ids 323-381 are empty) (179-181, 228 and 274 are empty) |

Snow tall-grass Opus check committed 8ad96b3.
Milestones: rebuild and reinstall the pack (`pwsh build.ps1 -Game D:\Games\vs-rtx-1.22.7\game`, then
`tools\vspt-pack\vspt-pack.exe install pack --mods D:\Games\vs-rtx-1.22.7\data\Mods --with conquest --game ... --force`)
every ~1,000 sheets, and at the end; `python tools/vsmat/vsmat.py viewer` at the end.

Milestone 1 (2026-10-10 01:50, 1,136 sheets, ca8a505): pack rebuilt from a clean `git worktree` of HEAD and installed with
`vspt-pack install pack --mods ... --with D:/vspt-packs/conquest/conquest --game ... --force` (the `--with conquest` relative
form needs the submodule checked out, which a bare worktree lacks). 105 kit problems, all one cause: 16 Conquest textures
named `.png` are GIF files (`block/stone/rock/conquest/halite/sides/2` to `16`, `block/liquid/lava`); the game decodes them
by content, the kit and the renderer's PngReader do not. Plus the 61 Adam7-interlaced PNGs already noted. Both go to the
png-lowbit session and the final report; the sheets are still authored.

Library wants from agents: a dusty crack in glass (darker and smoother than @stone.crevice, r0.5-0.6) for obsidian fissures (batch 19); a weathered-obsidian rind entry was asked for by the rejected first pass and is not wanted.

Milestone 2 (2,260 sheets, c47f050): pack rebuilt from a clean checkout and reinstalled; 169 kit problems: the 16 GIF-named PNGs (halite sides, lava) plus the Adam7-interlaced PNGs now authored (suevite sides and others); both are the known PngReader limits, nothing new.

Milestone 3 (3,185 sheets, 70f4b58): pack rebuilt from a clean checkout and reinstalled; kit problems are still only the GIF-named and interlaced PNGs.
Kit note (milestone 3): 3 snow tall-grass textures that exist in both vanilla (48x48) and Conquest (64x64) (veryshort-south, verytall-north, verytall-south) are checked by the kit against the vanilla size and their maps skipped: vspt-pack resolves a `--with` mod texture that shadows a vanilla one to the vanilla file. Kit bug for vs-rtx (ModMaterialCheck/MaterialPackBuilder origin precedence); the sheets are right. eaten-north collides too but did not error.
Batches 173-178 (polishedrock-old cobbled, one rock each) now carry their rock's 8 `cobbled/top` tiles too (26 textures each), so one agent does the whole block; 179-181 are empty.
Milestone 4 (4,019 sheets, e046edb): pack rebuilt from a clean checkout (the submodule junctioned in from the main checkout, the pack exe run from the main checkout's tools folder) and reinstalled; 169 kit problems, still only the GIF-named and interlaced PNGs.
Lists 185/186 and 188/189: conglomerate-inside and slate-inside moved to sit with their blocks' sides.
Decision: the old polished full cut is one finish (@stone.polished-dull face, @stone.polished-edge frame, drawn pits and cracks @stone.crevice, strength 0.3) across its six rocks, because the rocks share recoloured drawings; the modern polishedrock set keeps per-rock gloss. Art defect: polishedrock-old/full/limestone7.png texel (18,28) has alpha 125, so the maps carry a hole there (for the final report).
Lists 200/201: agedbrick/phylite1 (Conquest's misspelling of phyllite) moved to sit with the phyllite block.
Template stub: vsmat init writes the notes placeholder 'what this surface is, and why the values below'; agents must replace it. Found and stripped from polished andesite (8) and gravel basalt/granite sides 1 and 10 after the fact.
Lists 227/228: plaster/plain's two parts merged into 227 (25 textures), 228 empty.
Decision (aged brick rubble drawings shared by granite, claystone, sandstone): the pale lines are the mortar network (hue-keyed @stone.mortar, recessed) and the dark bands above them are the stones' shaded undersides (stone, held at 4), as the cobblestone/drystone sheets read painted-lighter pointing. Granite 1-16 and claystone 1-16 had read it inverted and are being redone by the sandstone agent.
Bookkeeping for the final report: aged brick peridotite's pale pointing is entered as @stone.crevice (same r0.95 as @stone.mortar, no render difference); the stone brick peridotite sheets use @stone.mortar per the pointing rule.
Library want (batch 218): a soil crack entry, rougher and a little darker than the earth, for shrinkage cracks in dirty gravel; @stone.crevice used meanwhile.
Lists 241-246 regrouped by tree species (bark -h, vertical bark, treetrunk and the debarked tiles that were in 246, of one tree in one batch): 241 aged+baldcypress+cypress, 242 ebony, 243 larch+purpleheart, 244 redwood, 245 walnut, 246 kapok.
Lists 233/234: flooring/packeddirt1a-1d moved to 233 with packeddirt2-6 (one block).
Milestone 5 (5,027 sheets, 3453cd5): pack rebuilt from a clean checkout and reinstalled; 219 kit problems: 45 GIF-named PNGs (halite, lava), 146 interlaced PNGs, 28 tall-grass size mismatches (block/plant/tallgrass/free/*, vanilla 48 vs Conquest 64: the kit origin-precedence bug noted at milestone 3). Nothing new.
For the final report: soil roughness tiers by height. The sample fertility soil sheets (accepted) tier roughness by crumb height; the bony soil, dirty gravel and termite mound sheets use one soil finish. Both read fine; unify if Chris wants one convention.
Lists 248-255 regrouped: planks by species (sides, top, bottom together); wood-generic and barrel/cured-bushmeat moved into 256.
Library want (batch 234): a loose straw or hay entry (opaque, r about 0.8); @plant.kindling r0.78 used meanwhile, as the cob sheets do.
List 247: planks/acacia/bottom/1-4 moved to 248 with acacia's sides and top.
Lists 264-274 regrouped: quad/debarked and quad/placed logs by species with their ends; the misc wood items stay in 264.
Library wants (batch 257): @food.rot for rotted food (@wood.rotten used), a granular salt entry (@stone.halite-face r0.45 used), an upholstery cloth entry (@cloth.wool used).
Library wants (batch 258): a blackened or forged iron entry with a lower albedo target for nails and tacks (@metal.worked a0.2-0.3 used); a paper-edge entry; ribbon or wax.
Note for batch 410/411: block/coal/charcoal is pixel-identical to firewood front10 and side10 (done in 263: @misc.charcoal, luma relief); carry that reading.
Library wants (batch 264): a shake or split-shingle entry in wood.txt (@wood.raw used), a twig bark entry, a treenail entry distinct from end-grain.
Tool want (batch 265): a round_columns/round_rows option with a period, for tiles that hold two cylinders (quad log bundles); the quad sheets put the lean in the height profile meanwhile.
Lists 275-279 regrouped: each shingle species' ridge tile (shingles/ridge/<species>_ridge1) sits with its shingles; acacia_ridge1 joins 275 beside the done acacia shingles.
Decision (batch 271): the placed quad bundles keep their bark, so they take the bark legend (@wood.bark, @wood.bark-furrow for cracks and the joint, strength 0.9) over the debarked quads' roundness profile; placed ends match the debarked ends (joint @wood.raw). placed/ends/aged, walnut and oak are pixel copies of the debarked ends of the same name.
Interruption (2026-10-10): the Sonnet weekly usage limit stopped all eight running agents (254, 255, 266, 272, 273, 275, 276, 277) mid-batch; after the reset each was resumed from its transcript with its on-disk state (266 and 273 were complete on disk, the rest 6 to 19 of their sheets done).
Batch 273: the Sonnet agent reported its 20 placed bark side sheets as a size-filtered threshold draft (no per-texel reading); redone on Opus to typed readings matching placed/acacia. The five ends sheets stand.
Batch 272: the Sonnet agent reported ebony, kapok, larch and maple placed sides as a colour-cluster draft with no per-texel edits, and the five ends' pores from a contrast filter; those 20 redone on Opus; its birch 1-4 (typed paper and bark runs) stand. Batch 276: the shingle species are acacia's drawings recoloured; grids carried after each joint and shadow row was checked on the species' own art; the ridge tile is a cutout atlas (cap boards along the top, a narrow piece at the right, a shingle course below), tile = clamp.
Lists 279/280: block/wood/trunk/hardware moved to 279 beside trunk/chest (one block).
Note (batch 275): shingles/aged1-6 are recolours of walnut1-6, not of acacia (279 told to carry aged); bamboo roof uses @plant.cane, @plant.cane-node and @wood.plank-gap at 0.4 as planks/bamboo-side.
Lists 285-291 regrouped by plant: 285 small leaves + all bamboo; 286 big blueberry and currant bushes; 287 small blueberry; 288 small cranberry; 289/290 small currant (branches, leaves, blackcurrant / redcurrant, whitecurrant); 291 flax and the rest.
Library wants (batch 282): @plant.needle (thinner than a broad leaf) and @plant.cone for conifer cards; @plant.leaf and @plant.stem r0.8 used.
Milestone 6 (6,005 sheets, 52cb4798): pack rebuilt from a clean checkout (submodule junctioned in, pack exe from the main checkout) and reinstalled into D:/Games/vs-rtx-1.22.7/data/Mods/conquestpbr; 261 kit problems: 45 GIF-named PNGs, 118 Adam7-interlaced PNGs (suevite, scoria and andesite sides, ebony vertical bark, some soil), 32 tall-grass size mismatches, and a new class of 66 low-bit (4-bit palette, non-interlaced) PNGs under block/stone/plaster/plain (50) and block/soil/bony (16) that the kit's PngReader rejects (the sheets are authored; for the png-lowbit session and the final report). Nothing else new.
Notes (batch 279): sieve_pan is a wooden panning pan (no mesh drawn), @wood.plank; table/aged is its own drawing (@wood.raw, painted plaque flat); the marble tables carry table/normal's wood with @stone.polished-high slabs at strength 0.3; trunk/chest matches chest/aged/agedchest's layout (iron @metal.worked a0.2); trunk/hardware is one iron finish (warning justified, nothing in the pack references it). Library note: the brief's "@leather" is @misc.leather.
Notes (batch 280): workbench faces one legend (@wood.plank, gaps, @metal.worked fittings and tool heads, @metal.sheet saw blades, @wood.plank-worn handles, @wood.rotten standing in for shavings and sawdust); bald cypress leaf cards split twig from needle on dark connected texels with every quadrant checked by eye (the art is purple-brown twigs under grey needles); branch cards: @plant.stem twigs, @wood.bark boughs, @plant.lichen streaks, @plant.leaf-dry dead-leaf clumps. Library want: @wood.sawdust.
Decision (batches 280/283): small/baldcypress1-4 are pixel-identical to large/baldcypress1-4; the two agents read them differently (280: every dark connected texel twig, 520 per card; 283: twig by drawn colour, 370-460). The large cards now carry the 283 reading (coordinator, follow-up commit). Also: small cypress, kapok, larch and maple cards are the large cards' art; redwood leaf cards are larch's drawings recoloured; pine cones are @plant.stem r0.8 on pine only (larch and redwood keep them twig).
Decision (batch 286): berry bush leaf cards are one finish each (@plant.leaf-waxy for blueberry, @plant.leaf for currant; no waxy patch cut out of the brightest leaflets as the vanilla sheets did), stem cards one @plant.stem; strength 0.5 leaves, 0.55 stems; the one-finish warning on those cards is expected.
Note (batch 287): small berry bush branches cards are @plant.stem at 0.5 (the big bush stem cards are 0.55); berries and blossoms as per-unit bodies with the brightest texel raised, as the vanilla sheets.
Note (batch 285): bamboo/stem1-3 and leaves1-3 are foliage cards, foliage-flowerpot and -planter are tinted foliage rosettes with no pot drawn (unused by any shape), stem-brown and stem-green are opaque culm atlases (@plant.cane round profile, @plant.cane-node rows, @wood.end-grain r0.75 cut walls, wrap, 0.4). Corrective pass asked for the six foliage cards (texel-by-texel check) and the final-rule check on the small cards.
Note (batch 288): cranberry blossoms are plus-shaped crosses read as @plant.petal with @plant.petal-shaded only at the dark heart (height 3), unlike 287's per-unit sunlit/shaded split on blueberry blossoms; both readings follow their own art.
Decision (batch 291, crops): flax stalks and leaves are one @plant.grass-blade finish differing in relief only (stalks 5, leaves 3-5), buds and flowers @plant.petal tiers, green capsules @plant.pod tiers, the dried stage 9 @plant.stem stalks, @plant.grass-dead leaves and @plant.seed-head bolls; strength 0.5, clamp; stages 1-5 carry the one-finish warning. Other crops match this.
Decision (batch 292, ferns): pinnae @plant.leaf, stipes and midribs @plant.stem, the cinnamon fern's fertile plumes @plant.seed-head; deer fern cards are near-greyscale tint bases with no stalk colour, so they are one @plant.leaf finish (warning expected). Other ferns match.
Note (batches 289/290): the currant flower cards have 13-35 texels per card whose height tier is the opposite of their drawn light (adjacent swapped pairs), the same on all three colours; the coordinates are in the 290 agent's scratch flower_final.json. Cosmetic; left for a later pass.
Decision (batch 296, flowers): petal tiers (@plant.petal, -sunlit, -shaded) by each blossom's drawn shading with cut-offs from the family's own tonal range; packed flower discs and woolly bracts take @plant.seed-head tiers; pure-white and saturated-orange petals take g0.85 to sit under the albedo ceiling.
Note (batch 294): the agent's sheet writer had truncated notes containing the phrase 'tile = clamp' (bluebell1 and its fern sheets); fixed and all 21 notes rewritten. Fern tree bark is a fibre mat: @wood.bark with @wood.bark-furrow voids, 0.9, wrap.
Note (batch 298): petal/horsetail1-5 are fully transparent placeholders in Conquest (empty sheets, as none.mat); horsetail_1-5 are the plant (needles @plant.grass-blade one finish, axis @plant.stem by coordinate chain), the same silhouette as stem/horsetail1-5. Heather bells tiered by their own dim range.
Lists 307-312 regrouped so each fruit tree species (bark, treetrunk, branch, leaves, largeleaves, blossom, largeblossom, fruiting, ripe, empty) sits in one batch; 312 holds three species (31).
Decision (batch 302, flower stem cards): greyscale tint-base art, tinted = true, @plant.leaf with heights by drawn grey, stalks @plant.stem by explicit coordinate runs (one-texel lighter lines rising from the base to a flower), clamp, 0.5.
Note (batch 303): stem cards' stalks are read by shape (a one-texel line of four or more texels), leaf heights by local contrast; tinted = true from the shape faces' climatePlantTint. catmint stem cards are all leaf.
Note (batch 306): redtop grass stem cards are one @plant.grass-blade finish, western gorse stem cards one @plant.stem (spiny shoots, no leaves), stem/transparent is an empty placeholder used by Conquest's flower patch.
Lists 313/314: grassroofing/normal/center moved to 314 with the normal set.
Decision (batch 307, fruit trees): cards are painted-colour 64x64 cutouts (not tint masks); bark @wood.bark/@wood.bark-furrow 0.9 wrap, treetrunk end-grain inset flush in a bark field (clamp 0.7); foliage one leaf finish per species (@plant.leaf-waxy for glossy leathery species: breadfruit, mango, orange, lychee, olive; @plant.leaf for cherry, peach, pear, apples), @plant.stem twigs, @wood.bark boughs (2x2 rule), light in height 3-5; blossoms @plant.petal tiers; fruit bodies @plant.rind (brightest texel raised) for breadfruit-like fruit, the berry family for glossy drupes and pomes; empty cards are fully transparent. Library want: @plant.rind-sunlit/-shaded.
Lists 319/320: papyrus harvested moved to 320 with papyrus normal (one plant).
Note (batch 309): olive fruiting/ripe cards draw no olives (lit single texels only), so they are leaf sprays with no fruit entry; mango fruit @plant.berry (a satin smooth-fruit entry about r0.40 wanted).
Decision (batch 313, thatch): one @plant.kindling finish (loose combed stems, no weave, no moss drawn), relief from the drawn stems (lit runs 5, dark runs 3 over the detail draft), slope tiles wrap, tops/center/ridge/ends clamp (the tops' lattice does not repeat), strength 0.8 (ends 0.6, a directionless mottle).
Note (batch 311): pink apple foliage has dried blade patches as @plant.leaf-dry; pear fruiting cards are whole branches with fruit; pear blossom cards have partial-alpha texels shipped as drawn (no ship_alpha).
Note (batch 312): fruittree/sticks1 is pixel-identical to pear/sticks1 and now carries its reading (coordinator); pomegranate fruit @plant.pod r0.5 (a leathery fruit skin entry wanted); apple dried blades @plant.leaf-dry.
Daub lists merged so each block (25 tiles) is one batch: see the list headers; the odd ids after each merged pair are empty.
Decision (batch 315, potted plants): the potted cards are the plant alone (no pot drawn), painted colour, not tinted; one @plant.leaf finish, stalks @plant.stem by the stem-card shape rule, petal tiers by each species' own range, cooper's reed @plant.grass-blade with @plant.seed-head spikes.
Note (batch 314): straw1 is byte-identical to grassroofing/normal/ridge (the thatch eave fringe) and straw-winter is its greyer recolour with no snow drawn; the normal set is the aged set recoloured (tops shuffled).
For the final report (batch 322): brown/cracked6, 11, 15, 16, 20, 21 and 24 each keep one lone dark texel as a crack (against the no-lone-speck rule); the ash recolours drop it. The agent's write to the committed brown sheets was denied by the permission system, so the seven brown texels are left as they are (prepared fix in scratchpad s322/fixbrown.py).
Decision (batch 318, reeds): blades one @plant.grass-blade finish, dry sheath at the foot @plant.grass-dead only where drawn brown, not tinted (olive art), harvested cards are the lower part of the normal cards (identical texels carried), the _top_N cards are fully transparent overlay layers (empty sheets), clamp, 0.5.
Note (batch 324): the ash normal daub tiles are their own drawings, not brown recolours (no window matches); plain render, no cracks drawn, one @clay.raw body.
Note (batch 336): the daub normal tiles of browngolden are the ash normal paintings recoloured (0.99), not brown's; the other colours' normal tiles should carry ash normal.
Note (batch 330): blue normal daub tiles: ten are the ash paintings, fifteen are their own (hand-picked cracks on 2, 6, 7, 15, 21); the daub 'normal' sets vary by colour, so each colour's normal tiles are checked tile by tile.
Decision (batch 321): fire brick uses @clay.firebrick (dense pale refractory), red and brown bricks @stone.brick as the done brick sheets; water lily pads one @plant.leaf-waxy finish (vanilla's five brightness tiers not copied), class = cutout, 0.4; lily5's flower petal tiers with @plant.seed-head stamens. Library wants: a stamen entry, a floating-leaf entry.
Lists 382-388 regrouped by vessel kind (bowls, crocks, crucibles+oil lamps, flowerpots, jugs+oven, planters, pots).
Milestone 7 (7,041 sheets, e3c7e685): pack rebuilt from a clean checkout and reinstalled into D:/Games/vs-rtx-1.22.7/data/Mods/conquestpbr; the build reported 7,039 of 7,041 sheets built without errors (the two are not identified: the script kept only the last 15 build lines; all committed sheets have maps in the pack, so the final build will log in full and name them); 394 kit problems: 45 GIF-named PNGs, 118 interlaced, 66 low-bit, 165 size mismatches (the kit origin-precedence bug, now also on Conquest's 64x64 flower petal and stem cards, small berry bush cards and fruit tree cards that shadow 32x32 vanilla names). Nothing new in kind.
Lists 389/390: refractory tier3 moved to 389 with tiers 1 and 2; 390 is the black clay shingles alone.
Lists 390-397 regrouped: clay shingles by colour with their ridge and top pieces; trailing ids emptied.
Lists 396-399: the storage vessels (48) in 396 (with the shingle wood base), 397 and 398; 399 empty.
List 400: glacier horizontals moved from 399 to sit with the glacier verticals.
Note (batch 389): the refractory tier1-3 fronts are pixel-identical per number; dark joints with no pale pointing are @stone.crevice (pointing rule), body @clay.firebrick, 0.5, wrap.
Decision (batch 382, clay vessels): fired vessels one @clay.fired body (no glaze drawn; the ten pigments one vessel), raw colourways @clay.raw, form in the height only, strength 0.3, clamp; the bowl atlas is a bowl lamp with a flame (@emitter tiers, 8000 nits, 1900 K), wick, oil, chain and bracket; the raw clay cube faces @clay.raw 0.65 wrap; bloomery joints @stone.crevice, soot only where black. Crock labels @misc.paper (a label entry wanted); jug stoppers @wood.raw (a cork entry wanted); the oven's soot hand-set. Library wants: @misc.lamp-oil, @clay.raw vessel entry, @wood.cork, @misc.label.
Note (batch 388): dirty pots are the clean pot plus one shared crust overlay (pot/dirty): crust @food.crust r0.85 one step proud (a residue entry wanted).
Note (batches 385/387): glazed flowerpots and planters are separate vessel drawings each, @clay.glazed over the whole pot except boneash and loam (glaze over a bare red-brown lower half); earthern is unglazed fired.
Note (batch 393): the <colour>clay shingle sets are ribbed flat pans (fireclay drawing, grayclay a recolour), unlike blackclay's pantiles; ridge/fireclay_top1 and blackclay_top1 are one drawing: reconcile when 390 reports.
Note (batches 390-395): two clay shingle drawings: pantiles (blackclay, redclay, tanclay) and ribbed flat pans (fireclay, grayclay); blue is fish-scale. The <colour>_top1 ridge pieces are one drawing across colours: align after 390's correction.
Hold (batch 394): done, but red1-9 carry the blue grids that 390 is re-tracing, and orangeclay_top1 carries blackclay_top1; re-carry both after 390's correction, then commit.
To do when the shingles are all in (coordinator): unify the ridge pieces across colours: every <colour>_top1 with fireclay_top1's alpha carries its grids; fire, gray, orange and brown _ridge1 carry fireclay_ridge1's; black, red and tan _ridge1 are another drawing (black's reading). Then re-carry red1-9 from the re-traced blue sheets, commit 394.
Done (coordinator): ridge pieces unified: black, orange and tan tops carry fireclay_top1 (brown and gray already identical), orange ridge carries fireclay_ridge1 (gray and brown already identical), redclay_top1 carries fireclay plus its two extra covered texels; creamclay's top and ridge have their own coverage (left to 392); red fish-scale re-carried from the re-traced blue.
Lists 407-409: all lanterns gathered into 408; 407 is hay/normal, anvils and chandelier.
Decision (batch 400, ice): vanilla's glass scheme (class opaque, o1, emissive_nits 0.001, @ice.clear for fracture planes, @ice.body, @ice.bubbly for specks) but no gains: Conquest's ice art is already dark (mean linear about 0.3 against vanilla's target 0.48), so a gain would be a lift; relief from fractures only, which leaves the nine verticals (no fractures drawn) with flat heights. For Chris: if the glacier reads too dark or too flat in game, a gain on the body and bubbly entries, or a fine speck grain, is a one-line change per sheet.
Decision (batch 405, snow): vanilla's scheme with g0.96 (Conquest's snow peaks at 0.92), @snow.fresh body, @snow.crust only on drawn drift crests, @snow.sparkle on a handful of glints, 0.9, wrap.
Decision (batch 406): still water ships as painted, class = liquid, one @misc.liquid-surface finish, flat heights, strength 0.1 (a still-water library entry wanted); hay one @plant.kindling finish, no cord drawn, 0.85; snow layer tiles are the snow block tiles with softened edge columns.
Decision (batch 401, lake ice): pale blue cloudy ice with no cracks drawn: @ice.body with g0.83 (mean to about 0.48 linear), @ice.bubbly for the frost clouds typed by hand, frost at 5 on a 4 surface (a faint rim), no @ice.clear.
Note (batch 404): packed ice follows the glacier scheme with no gain (art mean 0.21-0.25 linear); lava follows vanilla's emitter tiers (3000 nits, 1400 K, s0.4 g0.6 base as vanilla); Conquest's lava.png is a GIF that vsmat reads but the kit's reader does not.
Note (batch 409): copper sheets @metal.sheet with sheet-bright rivets; the copper ridge is all verdigris; paper lanterns @misc.paper pleats with vanilla's paper-glow emission; the copper F0 warning on four sheets is the artist's mottle holding the metal gain (as anvil/copper).
Note (batch 408): lanterns @metal.sheet with sheet-bright rims, rings and hooks @metal.worked, the candle wax, wick and flame (8000 nits, 1900 K, ref level 18), the grip @wood.plank-worn; the rings come out bright on dark metals and dark on gold by the one-gain rule (a per-metal g is the fix if wanted).
Note (batch 410): the copper shingles are all green patina (@metal.verdigris dielectric throughout, as vanilla); torch holders the vanilla fire tiers at 10000 nits; candle flame as the bowl lamp; charcoal carries firewood front10. Six sheets (skep weave, wild hive, honeycomb, anthracite, bituminous) had finishes from luminance tiers and are being re-read.
Note (batch 412): primitivesurvival compost tiles are pixel copies of block/soil/farmland/fertcompost-dry and -moist and carry them; both carry the farmland reading of the 4x4 near-black square at x14-17 y14-17 as raised crumb (probably a planting hole; for the final report).
All batches committed 2026-10-10 21:10. Final clean-checkout build and install next.
Final (8,295 sheets, 3011b5ea): pack rebuilt from a clean checkout and reinstalled into D:/Games/vs-rtx-1.22.7/data/Mods/conquestpbr (21:35). The build reported 8,293 of 8,295 sheets built without errors; the two are being identified by a full-log build --all in the main checkout (the clean-build script's log path was wrong). 436 kit problems: 48 GIF-named PNGs, 122 interlaced, 66 low-bit, 200 size mismatches (origin precedence). Viewer regenerated (materials/preview/viewer, 21:34). Report: final-report.md.
Reinstalled from the main checkout at 22:03 after the two orange blossom sheets were fixed (eb337512); 436 problems, unchanged classes. Run complete.

## Follow-up (2026-10-10, evening): Chris: "tackle all of those. Delegate to opus subagents."

Six Opus agents launched at once:

| Work | Where |
| --- | --- |
| `vspt-pack` `--with` origin precedence (the 200 size mismatches) | vs-rtx, claim `kit-with-precedence`, worktree `D:\vs-rtx-worktrees\kit-with-precedence` |
| PngReader: Adam7, 1/2/4-bit (cherry-pick of `claude/png-lowbit` ad1f51cb4), GIF by signature | vs-rtx, claim `png-formats`, worktree `D:\vs-rtx-worktrees\png-formats` |
| brown daub lone specks, compost planting hole, currant tier swaps, soil roughness convention | conquest sheets |
| library entries the agents wanted (`@soil.crack` first), sheets moved onto them | conquest library and sheets |
| `round_columns` period option, `status` miscount; quartered log bundles converted | conquest tool |
| glacier and packed ice: measured against vanilla and the contract; gain or grain if warranted | conquest ice sheets |

Coordinator commits the conquest changes per agent, rebuilds the kit from main, reinstalls, deploys the reader.

### Follow-up results (2026-10-10, evening)

| Work | Result | Where |
| --- | --- | --- |
| Kit precedence | `MaterialPackBuilder.Size` sized textures from the game's file before any `--with` origin; now the last `--with` mod that ships the path wins, as in game load order. Size mismatches 200 to 0. Test `A_with_mods_texture_sizes_maps_for_the_vanilla_path_it_shadows_and_the_last_mod_wins`. | vs-rtx main 6406f9db4, merge f91153872; note in `release` claim (kit 1.0.1) |
| PNG reader | Every PNG colour type at 1/2/4/8/16 bits, plain and Adam7 (png-lowbit's commit cherry-picked), tRNS colour key honoured, GIF87a/89a by signature through a new `GifReader` (first frame, LZW, interlace, transparency). 304 tests; 17,924 Conquest and vanilla pictures match Pillow byte for byte. Install with both fixes: "No problems.", 8,295 maps. The runtime mod reads through the same reader (`DecalAtlas`, `FarTerrainClient`, `LiveLink`). | vs-rtx main c2da50447, 623dce72d, e0403e936, 9f2d310a1, 1818f6385; `png-lowbit` and `png-formats` claims released |
| Ice | Glacier `g1.47` (0.33 to 0.48), packed `g2.07` (0.22 to 0.45, the largest gain keeping the brightest 1 % under 0.9), one gain per block on every entry including cracks; glacier verticals get 57-74 single-texel pits from the art's dark specks, clusters thinned, strength 0.3. Lake ice unchanged. Open: glacier and packed horizontals' bodies are still flat apart from cracks. | conquest 265eabc2 |
| Corrections | Brown/cracked 6, 11, 15, 16, 20, 21, 24 grids now equal ash's. Compost hole: not in the art, notes corrected only. Currant cards: 48 raised, 13 lowered, 5 to the ordinary tier, 2 left; card 5 follows cards 2 and 4. Soil: tiered convention (the reference soils', 201 of 313) applied to fertmedium/fertverylow farmland, packed and dry packed dirt, bony (34 sheets, finishes only); clay, muddy and sludgy gravel left. | conquest 8fd42e88; follow-up on card 2's inverted folds running |
| Tool | `round_columns = <deg> [x<N> \| period <texels>] [offset <texels>]`; old path byte-identical (33 sheets, 114 files). `status`/`viewer`/`drawings`/`clone` accept any folder spelling; `selftest`. Quad log bundles (155 debarked and placed sides) moved from height-grid lean to `10 x2`; ends untouched. Not done: vs-rtx's skill copy of vsmat (`.claude/skills/vsrtx-texture-author/scripts/vsmat.py`) has neither change. | conquest 078d0794, 398ad565 |
| Library | Added `@soil.crack`, `@stone.obsidian-fissure`, `@plant.needle` t0.3, `@plant.cone`, `@food.rot`, `@food.salt`, `@food.residue`, `@metal.blackened` (dielectric coating; crate nails and chest fittings keep the painted dark), `@misc.coal`, `@wood.cork`; 167 sheets moved, grids untouched. Declined: straw (kindling and straw-woven bracket it; the r0.78 override sheets are all in `block/soil/cob` and `flooring`), rind tiers (would be a brightness cut), pomegranate/mango/pear (`@food.peel` exists), stamen (`seed-head` right), floating leaf, upholstery (wool), paper edge, label, solder (`cast`), shake, twig bark (`stem`), treenail (end grain), sawdust (0.90 vs 0.92), lamp oil (r0.08 right), raw-clay vessel (`raw-packed` exists), still water (the tracer shades water itself). Possible later moves: mango/pear fruit and `item/food/fruit/pear` to `@food.peel`; raw jugs to `@clay.raw-packed`; `block/liquid/water*` to skip.txt; `vsmat library` MISSING lines come from notes (`@plant.grass`, `@wood.sawdust`), not legends. | conquest 85f3e78e |

Kit binary in `tools/vspt-pack` (git-ignored) republished from vs-rtx main 563572e7e. Worktrees `kit-with-precedence` and `png-formats` removed. Deploy of main to the test install started (engine, native, mod) so the game's reader takes the new formats.

Final: clean checkout of 25f0c1bc built 8,295 of 8,295 with no errors and no stale committed maps; installed 23:36, "No problems." Viewer regenerated. Report appended to final-report.md.

## conquestpbr 0.1.3 (2026-11-24): vanilla's changes since 0.1.2, and glowing glaciers

Chris: "Update the conquest pack with the ice fix and all of the lamp brightness and colour fixes from the vanilla pack,
as well as fire pits etc." Players on Conquest report glacier ice glowing at night. Every vs-rtx change since 0.1.2
(28f68b84, 2026-10-13 23:38) to `materials`, the authoring skill, `docs/decisions`, `docs/lighting.md` and
`src/VsRtx.Capture` was read. The 1.22 sheets vanilla changed are `block/fire`, `fire-green`, `wood/firepit/fire`, the
glowworm's five and two cave-art overlays; Conquest repaints none of them, and none of its patches touch the firepit,
the Jonas lamps or the glowworms, so VSPT: Materials carries those to Conquest players. The rest (some 1,160 added
sheets) are 1.23 textures or VSPT's own plaque faces.

| Change | Here |
| --- | --- |
| Oil lamp, decision 0033 (flame on block/fire's own texels, 110,000 nits, amber `c` colour, 2,360 lm) | bowl lamps (13 sheets) to 2,360 lm in the amber (a1dc7fea); vsmat's `c` token ported (eaf52ca2). Their shapes are named by no blocktype in Conquest 1.0.7. Conquest's own oil lamp draws block/fire, so VSPT moves its flame as vanilla's; its flame is twice as tall, so about twice vanilla's light (code or Chris) |
| Glacier glow | one rule, `pack/rules/game/glacier-ice.json`, for every `block/liquid/ice/glacier*` (6cad75b5) |
| Jonas lamps, glowworms, cave art, campfires and firepits, contracts 1.15 to 1.17 | not applicable: not repainted here, or runtime only |
| Plaques (decision 0039) | not done: Conquest repaints `block/metal/sheet/copper1`, so a copper plaque's copy carries Conquest's art under VSPT: Materials' copper plaque maps and base colour; the kit cannot ship maps for the plaque copy, which is no asset |

Glacier: `glacierice` and the meltable `ice-glacier` have glowLevel 16, and the renderer lights any texel by it whose
texture authors no emissiveNits. The meltable kind's `block/liquid/ice/{type}*` resolves by prefix to vanilla's
glacier1-4 and Conquest's 18 tiles. Baked on a synthetic Conquest glacier (VsRtx.MaterialBake, 22 glacier textures):
VSPT: Materials 122.3.0 alone, 4 of 22 not a light (Conquest's 18 glow); with 0.1.2, 22 of 22; with no material pack
and 0.1.2, 18 (glacier1-4 glow); with no material pack and 0.1.3, 22. So a player sees the glow without conquestpbr;
with it, only if their VSPT: Materials lacks glacier1-4 (every release since the fix of 2026-09-28 has them).

Build: clean checkout of 3491c24d, `build --all` 8,295 of 8,295 without errors, no committed map changed; `vspt-pack zip`:
2 rule files, no problems, `conquest/pack/build/conquestpbr_0.1.3.zip` (24,079 KB). Not installed.

