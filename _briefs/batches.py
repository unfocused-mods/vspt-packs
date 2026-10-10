"""Cut the remaining Conquest textures into agent batches that never split a block.

A block is a folder plus a name stem (trailing digits and -h/-N suffixes removed); a CTM set (a folder of numbered
tiles) is one block. Batches hold up to MAX textures; a block larger than MAX is split into chunks of at least MIN,
flagged so the agents match the first chunk's sheets. Prints a summary and writes batches.json.

Usage: python batches.py [--max 22] [--min 12]
"""
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path("D:/vspt-packs/conquest")
TEX = ROOT / "conquest/assets/game/textures"
SRC = ROOT / "materials/src/game"
MAX = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 22
MIN = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 12

skips = [l.split("#")[0].strip() for l in (ROOT / "materials/src/skip.txt").read_text(encoding="utf-8").splitlines() if l.split("#")[0].strip()]


def skipped(t):
    return any(t == k or t.startswith(k.rstrip("/") + "/") for k in skips)


def block_of(tex):
    folder, name = tex.rsplit("/", 1) if "/" in tex else ("", tex)
    stem = re.sub(r"(-h)?\d*$", "", name)
    stem = re.sub(r"-(north|south|east|west|top|bottom|side|up|down)$", "", stem)
    # a folder of bare numbers is one block (CTM tiles, variants)
    if re.fullmatch(r"\d+", name):
        return folder
    return f"{folder}/{stem}" if folder else stem


# family order: the common world blocks first
ORDER = ["block/stone/rock", "block/stone/cobblestone", "block/stone/drystone", "block/stone/gravel", "block/stone/sand",
         "block/stone/sandwavy", "block/stone/polishedrock", "block/stone", "block/soil", "block/wood/bark", "block/wood/treetrunk",
         "block/wood/debarked", "block/wood/planks", "block/wood", "block/plant/leaves", "block/plant/grasscoverage",
         "block/plant/tallgrass", "block/plant", "block/clay/brick", "block/clay/daub", "block/clay", "block/liquid",
         "block/hay", "block/metal", "block", "item", "primitivesurvival", ""]


def rank(tex):
    for i, p in enumerate(ORDER):
        if tex.startswith(p + "/") or (p and tex.startswith(p)):
            return i
    return len(ORDER)


todo = []
for p in sorted(TEX.rglob("*.png")):
    tex = p.relative_to(TEX).with_suffix("").as_posix()
    if tex.endswith(("_n", "_m")) or skipped(tex):
        continue
    if (SRC / (tex + ".mat")).exists():
        continue
    todo.append(tex)

blocks = OrderedDict()
for t in sorted(todo, key=lambda t: (rank(t), block_of(t), t)):
    blocks.setdefault(block_of(t), []).append(t)

batches = []
cur, cur_blocks = [], []


def flush():
    global cur, cur_blocks
    if cur:
        batches.append({"textures": cur, "blocks": cur_blocks, "split": False})
    cur, cur_blocks = [], []


for b, texs in blocks.items():
    if len(texs) > MAX:
        flush()
        n = -(-len(texs) // MAX)
        size = -(-len(texs) // n)
        for i in range(n):
            chunk = texs[i * size:(i + 1) * size]
            if chunk:
                batches.append({"textures": chunk, "blocks": [b], "split": True, "part": i + 1, "parts": n})
        continue
    if len(cur) + len(texs) > MAX:
        flush()
    cur += texs
    cur_blocks.append(b)
flush()

for i, b in enumerate(batches, 1):
    b["id"] = i
(Path(__file__).parent / "batches.json").write_text(json.dumps(batches, indent=1), encoding="utf-8")
print(f"{len(todo)} textures to do in {len(blocks)} blocks -> {len(batches)} batches (max {MAX})")
fam = OrderedDict()
for b in batches:
    f = b["textures"][0].rsplit("/", 2)[0]
    fam[f] = fam.get(f, 0) + len(b["textures"])
for f, n in list(fam.items())[:40]:
    print(f"{n:5}  {f}")
