# Material values

Starting ranges for finishes the material library does not have yet. This is general
physically based guidance, not measurements from this game. The project's settled values
live in `materials/library/*.txt`, which sheets reference by name; when you need a new
finish, pick a value from the range here and add it there.

## Starting points

Roughness is perceptual (0 mirror, 1 chalk). All are `m0` unless marked.

| Surface | Roughness | Notes |
| --- | --- | --- |
| Rough stone: granite, andesite, cobble | 0.80-0.90 | glossy mineral flecks 0.5-0.6, sparse |
| Smooth or polished stone, marble | 0.35-0.55 | |
| Fired brick, terracotta, unglazed ceramic | 0.75-0.85 | mortar 0.90-0.95 |
| Glazed ceramic | 0.15-0.30 | |
| Dry soil, sand, gravel | 0.90-1.0 | |
| Wet mud, wet stone | 0.30-0.50 | |
| Raw wood, bark, debarked log | 0.75-0.90 | end grain rougher than face grain |
| Planed planks, worked wood | 0.55-0.70 | worn paths and handles 0.45 |
| Oiled or varnished wood | 0.30-0.45 | |
| Leaves, grass, plants | 0.50-0.65 | waxy leaves lower; `t0.4`-`t0.6` |
| Cloth, wool, linen, rope | 0.85-1.0 | thin cloth `t0.2`-`t0.4` |
| Leather, hide | 0.55-0.75 | |
| Paper, parchment | 0.80-0.90 | `t0.3`-`t0.5` |
| Bone, horn, shell | 0.40-0.60 | |
| Wax, tallow | 0.35-0.50 | |
| Glass | 0.05-0.10 | `class = glass`; dirt and frosting 0.4+ |
| Ice | 0.10-0.25 | snow 0.85-0.95 with sparse 0.4 sparkle |
| Gems, quartz, crystal | 0.05-0.20 | dielectric, never metal; facets via `[normal]` |
| Charcoal, coal, soot | 0.90-1.0 | coal faces can glint at 0.5 |
| Ember, lava crust | 0.90 | glowing parts `e0.6`-`e1` |
| Bare polished metal | 0.20-0.35, `m1` | the build lifts F0 (one gain per texture); `f0.5`-`f0.7` |
| Bare worked or hammered metal | 0.35-0.50, `m1` | |
| Cast or rough metal, anvil body | 0.50-0.65, `m1` | |
| Tarnish, patina, verdigris, oxide skin | 0.50-0.70, `m0` | a coating, so dielectric |
| Rust | 0.85-0.95, `m0` | |
| Paint, lacquer on anything | 0.30-0.60, `m0` | |

Metal reflection colour (linear F0) to aim for after `g`, as a sanity check on hue:
iron and steel are neutral grey around 0.55; silver 0.95 neutral; gold strong yellow
(about 1.0, 0.77, 0.34); copper orange-pink (0.95, 0.64, 0.54); brass and bronze between
gold and copper; lead and tin dull neutral 0.6; nickel alloys slightly warm 0.65.

## Emitters (`emissive_nits`, absolute luminance at `e1`)

Orders of magnitude, consistent with the table in `docs/hdr.md`. E1's emitter
calibration against the gameplay light grid may rescale these later; that is a scalar
change in the sheet header, not a repaint, which is why the mask stays relative.

| Emitter | `emissive_nits` | Colour | Flicker |
| --- | --- | --- | --- |
| Torch, firepit and forge flame | 10000 | `emissive_kelvin = 1900` | `0.15 8` |
| Candle, oil lamp flame | 8000 | `emissive_kelvin = 1900` | `0.08 5` |
| Lantern glass, paper lantern (diffused) | 1500 | 2200 K, or the glass colour | `0.05 5` |
| Lava, molten metal | 3000 | `emissive_kelvin = 1400` | `0.1 0.5` |
| Embers, glowing coals, heated metal | 300-1000 | 1000-1300 K | `0.2 1` |
| Glowworms, bioluminescence, faint runes | 2-20 | texel colour | none |
| Jonas-tech lamps and screens | 300-1000 | texel colour or `emissive_color` | none |

Lamps (lanterns, candles, chandeliers, torches, oil lamps, paper lanterns) are not taken from this
table: they are sized for vanilla's light from Conquest's own shapes (authoring.md, "Lamps give
vanilla's light"), whose table has their figures.

