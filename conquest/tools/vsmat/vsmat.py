#!/usr/bin/env python3
"""vsmat: hand-authoring tool for vs-rtx material maps (contract 1.1, docs/material-model.md).

  status  [prefix]         progress and the next textures without a sheet
  inspect <texture>        colour clusters, texel and luminance grids, upscaled preview PNG
  context <texture>        which blocks/items/shapes use it, and their material cues
  init    <texture>        scaffold a sheet (legend keyed by colour cluster)
  build   <texture>|--all  compile sheet -> _n.png, _m.png, review PNG; validate
  viewer  [prefix]         build the interactive before/after viewer for every sheet
  library [filter]         list the shared material library and how often each entry is used
  drawings <folder>        group a folder's textures into distinct drawings (recolours of one painting)
  clone   <master>         reuse a finished master sheet's grids for every recolour of the same drawing
  selftest                 check the tool: every spelling of a folder counts the same, header forms parse

<texture> is a path under textures/ without extension, e.g. block/stone/rock/granite1.
Sheets live in materials/src/<domain>/<texture>.mat and compile to materials/pack/ (both committed;
materials/preview/ is scratch and git-ignored).
Requires Pillow.
"""
import argparse, json, math, os, re, sys
from pathlib import Path
from PIL import Image

KEYS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
EMPTY = "."  # texel with coverage < 0.5
ARROWS = {"^": (0, 1), "v": (0, -1), "<": (-1, 0), ">": (1, 0),
          "q": (-1, 1), "e": (1, 1), "z": (-1, -1), "c": (1, -1)}
CUE = re.compile(r"blockmaterial|renderpass|drawtype|reflective|glow|lightHsv|"
                 r"lightAbsorption|walk\"?\s*:|place\"?\s*:|materialDensity|faceCullMode", re.I)


_WORKSPACE = None


def workspace():
    """The pack workspace this run is in, or None inside the vs-rtx repo.

    A workspace is a folder with a `vsmat.json`, found by walking up from the current directory. It is how a mod's
    textures are authored outside this repo (a hand-off repo per texture pack, docs/material-packs.md):

        {"assets": ["conquest/assets"], "domain": "game", "pack": "pack"}

    `assets`: asset roots, relative to the workspace. Under each, every folder with a `textures/` is an origin and its
    name is the texture domain (`survival` and `creative` are vanilla's `game`). `domain`: the default for sheets.
    `pack`: the vspt-pack project folder the maps are written to, in the kit's layout. Sheets, the library, previews
    and skip.txt keep this repo's layout under the workspace (materials/src, materials/library, materials/preview).
    """
    global _WORKSPACE
    if _WORKSPACE is None:
        _WORKSPACE = False
        p = Path.cwd()
        for d in [p, *p.parents]:
            f = d / "vsmat.json"
            if f.exists():
                cfg = json.loads(f.read_text(encoding="utf-8"))
                cfg["root"] = d
                _WORKSPACE = cfg
                break
    return _WORKSPACE or None


def repo_root():
    ws = workspace()
    if ws:
        return ws["root"]
    p = Path.cwd()
    for d in [p, *p.parents]:
        if (d / "docs" / "material-model.md").exists():
            return d
    sys.exit("run from inside the vs-rtx repository, or a pack workspace (a folder with vsmat.json)")


def default_domain():
    ws = workspace()
    return ws.get("domain", "game") if ws else "game"


def asset_origins():
    """[(textures folder, domain)], in search order: the test install's three origins, or the workspace's roots."""
    ws = workspace()
    if not ws:
        root = Path(os.environ.get("VS_RTX_TEST", r"D:\Games\vs-rtx-1.22.7")) / "game" / "assets"
        if not root.exists():
            sys.exit(f"assets not found at {root}; set VS_RTX_TEST (see docs/dev-fork.md)")
        return [(root / o / "textures", "game") for o in ("survival", "game", "creative")]
    out = []
    for r in ws.get("assets", []):
        root = ws["root"] / r
        if not root.is_dir():
            sys.exit(f"{ws['root'] / 'vsmat.json'}: assets root {root} is not a folder (a submodule not checked out?)")
        for d in sorted(root.iterdir()):
            if (d / "textures").is_dir():
                out.append((d / "textures", "game" if d.name in ("survival", "creative") else d.name))
    if not out:
        sys.exit(f"{ws['root'] / 'vsmat.json'}: no <domain>/textures folder under its assets roots")
    return out


_DOMAIN_OF = {}


def find_texture(tex):
    tex = tex.replace("\\", "/").removesuffix(".png")
    for base, domain in asset_origins():
        p = base / (tex + ".png")
        if p.exists():
            _DOMAIN_OF[tex] = domain
            return tex, p
    sys.exit(f"texture not found: {tex}")


def texture_domain(tex):
    if tex not in _DOMAIN_OF:
        find_texture(tex)
    return _DOMAIN_OF[tex]


def sheet_path(tex, domain=None):
    return repo_root() / "materials" / "src" / (domain or _DOMAIN_OF.get(tex) or default_domain()) / (tex + ".mat")


def pack_dir(domain=None):
    """Where a domain's maps go: this repo's pack (assets/<domain>/textures/...) or the kit project (textures/<domain>/...)."""
    domain = domain or default_domain()
    ws = workspace()
    if ws:
        return ws["root"] / ws.get("pack", "pack") / "textures" / domain
    return repo_root() / "materials" / "pack" / "assets" / domain


def maps_dir(domain=None):
    return pack_dir(domain) if workspace() else pack_dir(domain) / "textures"


def base_name(tex):
    """The de-lit base colour's file: <tex>.png in this repo's pack, <tex>.tracedalbedo.png in a kit project."""
    return tex + (".tracedalbedo.png" if workspace() else ".png")


def srgb_to_lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin_to_srgb(v):
    v = max(0.0, min(1.0, v))
    return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))


def luminance(rgb):
    r, g, b = (srgb_to_lin(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def cover_threshold(path, overlay=False, glass=False):
    """Alpha at or above which a texel carries a material (contract 1.3). 128 for an ordinary texture;
    for an overlay, half its own peak alpha, so a soft wash (dust, footsteps, a faint crack decal) is
    not silently discarded."""
    if glass:
        # in the glass class alpha is not coverage: >= 0.999 is an opaque surface, < 0.02 is absent,
        # anything between is glass. So a texel counts unless it is absent. Leaded glass has came at
        # alpha 255 and panes at 51 to 89: a peak-relative or fixed-half threshold drops the panes.
        return max(1, round(0.02 * 255))
    if not overlay:
        return 128
    peak = max((p[3] for p in Image.open(path).convert("RGBA").getdata()), default=255)
    # alpha >= 0.5 means byte >= 128 (127/255 is under a half), so halving must round up too
    return min(128, max(21, (peak + 1) // 2))


def load_indexed(path, clusters=12, cover=128):
    """-> (w, h, palette [(r,g,b)] dark to light, grid of palette index or None, lum grid, reduced?)

    Vanilla textures are painterly: most have hundreds of colours. Clustering to a handful
    shows the structure (crevice, body, highlight, rust patch) that materials follow."""
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    px = list(img.getdata())
    cov = [p for p in px if p[3] >= cover]
    colours = {p[:3] for p in cov}
    clusters = max(2, min(len(KEYS), clusters))
    reduced = len(colours) > clusters
    if reduced:
        fill = cov[0][:3] if cov else (0, 0, 0)  # keep empty texels out of the clustering
        flat = Image.new("RGB", (w, h))
        flat.putdata([p[:3] if p[3] >= cover else fill for p in px])
        q = flat.quantize(clusters, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE)
        pal = q.getpalette()
        rgb = [tuple(pal[i * 3:i * 3 + 3]) for i in q.getdata()]
    else:
        rgb = [p[:3] for p in px]
    palette = sorted({c for c, p in zip(rgb, px) if p[3] >= cover}, key=luminance)
    index = {c: i for i, c in enumerate(palette)}
    grid = [[index[rgb[y * w + x]] if px[y * w + x][3] >= cover else None for x in range(w)] for y in range(h)]
    lum = [[luminance(px[y * w + x][:3]) if px[y * w + x][3] >= cover else None for x in range(w)] for y in range(h)]
    return w, h, palette, grid, lum, reduced


def lum_levels(lum, lo_char=0, hi_char=9):
    vals = sorted(v for row in lum for v in row if v is not None)
    if not vals:
        return lum, 0, 0
    lo, hi = vals[len(vals) // 50], vals[-1 - len(vals) // 50]  # ignore 2% outliers
    span = max(1e-6, hi - lo)
    lev = [[None if v is None else max(lo_char, min(hi_char, lo_char + round((v - lo) / span * (hi_char - lo_char))))
            for v in row] for row in lum]
    return lev, lo, hi


def detail_levels(lum, radius=2, wrap=True, share=0.25):
    """Fine grain only: luminance minus its local mean (wrap-aware box of the given radius), then three
    levels by rank, so the low and high tiers each hold `share` of the texels. Broad mottle and painted
    gradients drop out; what is left is even across the tile and continuous over its edges."""
    h, w = len(lum), len(lum[0])
    hp = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if lum[y][x] is None:
                continue
            acc = n = 0
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    yy, xx = y + dy, x + dx
                    if wrap:
                        yy, xx = yy % h, xx % w
                    elif not (0 <= yy < h and 0 <= xx < w):
                        continue
                    if lum[yy][xx] is not None:
                        acc += lum[yy][xx]
                        n += 1
            hp[y][x] = lum[y][x] - acc / n
    vals = sorted(v for row in hp for v in row if v is not None)
    if not vals:
        return hp
    lo, hi = vals[int(len(vals) * share)], vals[min(len(vals) - 1, int(len(vals) * (1 - share)))]
    return [[None if v is None else (3 if v < lo else 5 if v > hi else 4) for v in row] for row in hp]


def axis_profile(lum, axis, wrap=True, smooth=2):
    """Mean luminance per column (axis 'columns') or row, smoothed; None for fully empty lines."""
    h, w = len(lum), len(lum[0])
    n = w if axis == "columns" else h
    means = []
    for i in range(n):
        vals = [lum[y][i] for y in range(h)] if axis == "columns" else lum[i]
        vals = [v for v in vals if v is not None]
        means.append(sum(vals) / len(vals) if vals else None)
    out = []
    for i in range(n):
        acc = k = 0
        for d in range(-smooth, smooth + 1):
            j = (i + d) % n if wrap else i + d
            if 0 <= j < n and means[j] is not None:
                acc += means[j]; k += 1
        out.append(acc / k if k else None)
    return out


def detrend(lum, axis, wrap=True):
    """Luminance with the broad column or row profile divided out, so what is left is local structure."""
    prof = axis_profile(lum, axis, wrap)
    good = [p for p in prof if p]
    mean = sum(good) / len(good) if good else 1.0
    h, w = len(lum), len(lum[0])
    return [[None if lum[y][x] is None else lum[y][x] * mean / max(1e-4, prof[x if axis == "columns" else y] or mean)
             for x in range(w)] for y in range(h)]


def grid_text(grid):
    return "\n".join("".join(EMPTY if v is None else KEYS[v] for v in row) for row in grid)


def upscale(img, target=512):
    s = max(1, target // max(img.size))
    return img.resize((img.width * s, img.height * s), Image.Resampling.NEAREST)


# ---------------------------------------------------------------- status

def load_skips():
    """materials/src/skip.txt: one texture path or folder prefix per line, then ' # reason'."""
    f = repo_root() / "materials" / "src" / "skip.txt"
    if not f.exists():
        return []
    return [ln.split("#", 1)[0].strip() for ln in f.read_text(encoding="utf-8").splitlines()
            if ln.split("#", 1)[0].strip()]


def clean_prefix(s):
    """A texture path or folder as typed -> posix, no './', no leading or doubled slashes, no trailing slash or extension.

    >>> [clean_prefix(s) for s in ("block\\\\plant\\\\flower\\\\", "./block//plant/flower/", "/item", ".", "item/x.png")]
    ['block/plant/flower', 'block/plant/flower', 'item', '', 'item/x']
    """
    parts = [p for p in s.strip().replace("\\", "/").split("/") if p not in ("", ".")]
    out = "/".join(parts)
    for ext in (".png", ".mat"):
        out = out.removesuffix(ext)
    return out


def texture_roots():
    """Folders whose layout below is the textures/ tree: the asset origins, the sheets and the built maps, per domain."""
    roots = [base for base, _ in asset_origins()]
    domains = {d for _, d in asset_origins()} | {default_domain()}
    src = repo_root() / "materials" / "src"
    if src.is_dir():
        domains |= {d.name for d in src.iterdir() if d.is_dir()}
    for d in sorted(domains):
        roots += [src / d, maps_dir(d)]
    return roots


def norm_prefix(prefix):
    """-> (prefix relative to textures/, is_folder), however the folder or texture was spelt.

    Forward or back slashes, a trailing slash or none, './', or the path of the same folder among the sheets
    (materials/src/<domain>/...), the built maps or the asset origin, relative to the workspace or absolute.
    `status`, `viewer` and `drawings` all name folders this way (a backslash or a materials/src prefix used to
    count nothing: 2026-10-10)."""
    s = prefix.strip().replace("\\", "/")
    if s:
        p = Path(s)
        cands = [p] if p.is_absolute() else [Path.cwd() / s.lstrip("/"), repo_root() / s.lstrip("/")]
        rel = None
        for c in cands:
            c = Path(os.path.abspath(c))
            for root in texture_roots():
                try:
                    rel = c.relative_to(Path(os.path.abspath(root))).as_posix()
                    break
                except ValueError:
                    continue
            if rel is not None:
                break
        if rel is not None:
            s = rel
        elif p.is_absolute():
            sys.exit(f"{prefix} is not under textures/, the sheets (materials/src/<domain>) or the built maps")
    s = clean_prefix(s)
    return s, s == "" or any((base / s).is_dir() for base, _ in asset_origins())


def status_counts(prefix, count=0):
    """-> (label, done, todo, skipped, the first `count` textures without a sheet)."""
    pre, folder = norm_prefix(prefix)
    done = todo = skipped = 0
    nxt = []
    seen = set()
    skips = [clean_prefix(k) for k in load_skips()]
    for base, domain in asset_origins():
        start = base / pre if folder else (base / pre).parent  # not a folder: a name prefix inside its parent
        if not start.is_dir():
            continue
        for p in sorted(start.rglob("*.png")):
            tex = p.relative_to(base).with_suffix("").as_posix()
            if tex in seen or tex.endswith(("_n", "_m")):
                continue
            if not (tex.startswith(pre + "/") if folder and pre else tex.startswith(pre)):
                continue
            seen.add(tex)
            if any(tex == k or tex.startswith(k + "/") for k in skips):
                skipped += 1
            elif sheet_path(tex, domain).exists():
                done += 1
            else:
                todo += 1
                if len(nxt) < count:
                    nxt.append(tex)
    label = (pre + "/" if pre else ".") if folder else pre + "*"
    return label, done, todo, skipped, nxt


def cmd_status(a):
    label, done, todo, skipped, nxt = status_counts(a.prefix, a.count)
    print(f"{done} done, {todo} to do, {skipped} skipped under '{label}'")
    for t in nxt:
        print("  " + t)


def cmd_selftest(a):
    """Checks that need no sheet: the folder spellings `status` accepts, and the round_* header forms."""
    import doctest
    dt = doctest.testmod(sys.modules[__name__], verbose=False)
    fails = dt.failed
    print(f"{'ok  ' if not dt.failed else 'FAIL'} doctests: {dt.attempted - dt.failed} of {dt.attempted} examples "
          f"(path spellings, round_columns / round_rows forms)")
    # every spelling of one folder counts the same textures
    src = repo_root() / "materials" / "src"
    sheets = sorted(src.rglob("*.mat"))[:1] if src.is_dir() else []
    folders = []
    if sheets:
        rel = sheets[0].relative_to(src)
        domain, parts = rel.parts[0], rel.with_suffix("").parts[1:]
        # its folder and the one above (a top-level folder is most of the tree: the whole-tree check covers it)
        folders = ["/".join(parts[:i]) for i in range(len(parts) - 1, 0, -1)][:2]
        folders = [f for f in folders if "/" in f] or folders[:1]
    origin = asset_origins()[0][0]
    for f in folders:
        spellings = [f, f + "/", f.replace("/", "\\"), f.replace("/", "\\") + "\\", "./" + f,
                     f"materials/src/{domain}/{f}", f"materials\\src\\{domain}\\{f}\\",
                     str(src / domain / f), str(origin / f), str(maps_dir(domain) / f)]
        res = {s: status_counts(s)[1:4] for s in spellings}
        want = res[f]
        bad = {s: r for s, r in res.items() if r != want}
        ok = not bad and want[0] > 0
        fails += not ok
        print(f"{'ok  ' if ok else 'FAIL'} status {f}: {want[0]} done, {want[1]} to do, {want[2]} skipped, "
              f"the same for {len(spellings) - len(bad)} of {len(spellings)} spellings"
              + "".join(f"\n       {s!r} gave {r}" for s, r in bad.items()))
    whole = {s: status_counts(s)[1:4] for s in ("", "./", "/")}
    ok = len(set(whole.values())) == 1
    fails += not ok
    print(f"{'ok  ' if ok else 'FAIL'} status of the whole tree, spelt '', './', '/': {sorted(set(whole.values()))}")
    print("selftest passed" if not fails else f"selftest: {fails} failed")
    sys.exit(1 if fails else 0)


# ---------------------------------------------------------------- inspect

def cmd_inspect(a):
    tex, path = find_texture(a.texture)
    w, h, palette, grid, lum, reduced = load_indexed(path, a.clusters, cover_threshold(path, a.overlay, a.glass))
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    print(f"{tex}  {w}x{h}  {len(palette)} " + ("colour clusters (the art has more colours; --clusters N to see finer or coarser)" if reduced else "colours (exact)"))
    if counts.get(None):
        print(f"transparent texels: {counts[None]} of {w * h} (class is cutout or thin)")
    print("\nkey  srgb     lin-lum  texels   (dark to light)")
    for i, c in enumerate(palette):
        print(f" {KEYS[i]}   #{c[0]:02x}{c[1]:02x}{c[2]:02x}  {luminance(c):.3f}   {counts.get(i, 0):5d}")
    rgba = [p for p in Image.open(path).convert("RGBA").getdata() if p[3] >= 128]
    if rgba:
        chans = [[srgb_to_lin(p[c]) for p in rgba] for c in range(3)]
        fmt = lambda f: "  ".join(f"{f(ch):.3f}" for ch in chans)
        print(f"\nlinear RGB   mean {fmt(lambda ch: sum(ch) / len(ch))}   min {fmt(min)}   max {fmt(max)}")
        print(f"gain g that puts the brightest channel's max at 1.0: {1 / max(1e-4, max(max(ch) for ch in chans)):.2f}"
              f"   (f pulls min and max toward the mean first, so a higher g fits when f > 0)")
    print("\ncolour grid:\n" + grid_text(grid))
    lev, lo, hi = lum_levels(lum)
    print(f"\nluminance grid (0 = {lo:.3f} linear, 9 = {hi:.3f}):")
    print("\n".join("".join(EMPTY if v is None else str(v) for v in row) for row in lev))
    out = repo_root() / "materials" / "preview" / (tex.replace("/", "__") + ".png")
    out.parent.mkdir(parents=True, exist_ok=True)
    src = Image.open(path).convert("RGBA")
    tiled = Image.new("RGBA", (w * 2, h * 2))
    for ox in (0, w):
        for oy in (0, h):
            tiled.paste(src, (ox, oy))
    sheet = Image.new("RGBA", (1024 + 16, 512), (40, 40, 40, 255))
    sheet.paste(upscale(src, 512), (0, 0))
    sheet.paste(upscale(tiled, 512), (528, 0))
    sheet.save(out)
    print(f"\npreview (single, then 2x2 tiled): {out}")


# ---------------------------------------------------------------- context

def cmd_context(a):
    tex, _ = find_texture(a.texture)
    stem = re.sub(r"\d+$", "", tex)
    parent = tex.rsplit("/", 1)[0] + "/"
    needles = [tex, stem] if stem != tex else [tex]
    exact, family = [], []
    for origin in sorted({base.parent for base, _ in asset_origins()}):
        for sub in ("blocktypes", "itemtypes", "entities", "shapes"):
            d = origin / sub
            if not d.exists():
                continue
            for p in d.rglob("*.json"):
                try:
                    text = p.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                if any(n in text for n in needles):
                    exact.append((p, text, origin.parent))
                elif parent + "{" in text or parent + "*" in text:
                    family.append((p, text, origin.parent))
    for label, hits in (("references", exact), ("templated references to the folder", family)):
        print(f"--- {label}: {len(hits)} files")
        for p, text, root in hits[:a.files]:
            print(f"\n{p.relative_to(root).as_posix()}")
            lines = text.splitlines()
            shown = 0
            for ln in lines:
                s = ln.strip()
                if (any(n in s for n in needles) or parent in s or CUE.search(s)) and shown < a.lines:
                    print("    " + s[:160])
                    shown += 1
    if not exact and not family:
        print("no references found: judge from the folder name and the art itself")


# ---------------------------------------------------------------- init

def cmd_init(a):
    tex, path = find_texture(a.texture)
    sp = sheet_path(tex)
    if sp.exists() and not a.force:
        sys.exit(f"sheet exists: {sp} (use --force to overwrite)")
    w, h, palette, grid, lum, reduced = load_indexed(path, a.clusters, cover_threshold(path, a.overlay, a.glass))
    lo_b, hi_b = (int(v) for v in a.band.split("-"))
    if a.detrend:
        lum = detrend(lum, a.detrend, wrap=not a.clamp)
    lev, _, _ = lum_levels(lum, lo_b, hi_b)
    if a.height == "detail":
        lev = detail_levels(lum, a.radius, wrap=not a.clamp)
    tiers = a.surface == "height" and a.height != "flat"
    if tiers:  # legend keyed by height tier instead of colour cluster: finish follows relief
        order = sorted({v for row in lev for v in row if v is not None})
        names = {v: KEYS[i] for i, v in enumerate(order)}
        grid = [[None if v is None else order.index(v) for v in row] for row in lev]

    fmt = "docs/sheet-format.md" if workspace() else ".claude/skills/vsrtx-texture-author/references/sheet-format.md"
    out = [f"# vsmat sheet. Format: {fmt}",
           f"texture = {tex}", f"domain = {texture_domain(tex)}", "contract = 1.1", f"size = {w}x{h}",
           "tile = clamp" if a.clamp else "tile = wrap", *(["overlay = true"] if a.overlay else []), *([f"delight_{a.detrend} = 0.85"] if a.detrend else []), "normal_strength = 1.0", "tilt = 25",
           "# class = opaque | cutout | thin | glass | liquid   (only to override the render pass default)",
           "# emissive_nits = 10000        absolute luminance in nits at e1 (see material-values.md)",
           "# emissive_kelvin = 1900       or: emissive_color = r g b  (linear Rec.2020)",
           "# emissive_flicker = 0.15 8    amplitude 0-1, then rate in Hz",
           "status = draft", "notes = TODO what this surface is, and why the values below",
           "", "[legend]", "# key = r<roughness> m<0|1> [e<emissive 0-1>] [t<translucency 0-1>]   # what it is"]
    if tiers:
        for i, v in enumerate(order):
            out.append(f"{KEYS[i]} = r0.85 m0      # TODO texels at height {v}" + (" (lowest)" if i == 0 else " (highest)" if i == len(order) - 1 else ""))
    for i, c in enumerate([] if tiers else palette):
        out.append(f"{KEYS[i]} = r0.85 m0      # TODO {c[0]:02x}{c[1]:02x}{c[2]:02x} lum {luminance(c):.3f}")
    out += ["", "[surface]", grid_text(grid), "", "[height]",
            "\n".join("".join(EMPTY if v is None else (str(v) if a.height != "flat" else "4") for v in row)
                      for row in lev), ""]
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {sp}")


# ---------------------------------------------------------------- sheet parsing

def parse_sheet(sp):
    head, sections, cur = {}, {}, None
    for n, raw in enumerate(sp.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.rstrip()
        if cur in ("surface", "height", "normal"):
            if line.startswith("["):
                cur = None
            elif line.strip():
                sections[cur].append(line.strip())
                continue
            else:
                continue
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.fullmatch(r"\[(\w+)\]", line.strip())
        if m:
            cur = m.group(1)
            sections.setdefault(cur, [])
            continue
        body = line.split("#", 1)[0]
        if "=" not in body:
            sys.exit(f"{sp}:{n}: expected key = value. Header values, including notes, must stay on one line")
        k, v = (s.strip() for s in body.split("=", 1))
        if cur is None:
            head[k] = raw.split("=", 1)[1].strip() if k == "notes" else v
        else:
            sections[cur].append((k, v))
    return head, sections


def load_library():
    """materials/library/<category>.txt, lines of 'name = tokens  # what it is'. Referenced as @category.name."""
    lib = {}
    d = repo_root() / "materials" / "library"
    for f in sorted(d.glob("*.txt")) if d.exists() else []:
        for n, raw in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            body, _, comment = raw.partition("#")
            if not body.strip():
                continue
            if "=" not in body:
                sys.exit(f"{f}:{n}: expected name = tokens")
            name, toks = (x.strip() for x in body.split("=", 1))
            lib[f"{f.stem}.{name}"] = (toks, comment.strip())
    return lib


def load_rock_kinds():
    """materials/library/rock-kinds.tbl: rock = body top fleck strength. Backs @rock.body / @rock.top / @rock.fleck."""
    kinds = {}
    f = repo_root() / "materials" / "library" / "rock-kinds.tbl"
    for raw in f.read_text(encoding="utf-8").splitlines() if f.exists() else []:
        body = raw.split("#", 1)[0]
        if "=" in body:
            name, vals = (x.strip() for x in body.split("=", 1))
            v = vals.split()
            kinds[name] = {"body": v[0], "top": v[1], "fleck": v[2], "strength": v[3]}
    return kinds


def parse_legend(entries, sp, refs=None, rock=None):
    legend = {}
    lib = load_library()
    kinds = load_rock_kinds()
    for k, v in entries:
        if len(k) != 1 or k == EMPTY:
            sys.exit(f"{sp}: legend key '{k}' must be one character, not '.'")
        if k in legend:  # a second definition would silently win; frost shipped a scaffold placeholder this way
            sys.exit(f"{sp}: legend key '{k}' is defined twice; delete the one you do not mean")
        vals = {"r": None, "m": 0.0, "e": 0.0, "t": 0.0, "g": 1.0, "f": 0.0, "s": 1.0, "a": 0.0, "o": None, "k": None, "c": None}
        toks = []
        for tok in v.split():  # @category.name expands to the library's tokens; later tokens override
            if tok.startswith("@rock."):  # the finish this rock type got in stone/rock, by role
                role = tok[6:]
                if not rock or rock not in kinds or role not in ("body", "top", "fleck"):
                    sys.exit(f"{sp}: legend '{k}': '{tok}' needs a header 'rock = <name>' from materials/library/"
                             f"rock-kinds.tbl and a role of body, top or fleck")
                tok = "@" + kinds[rock][role]
            if tok.startswith("@"):
                if tok[1:] not in lib:
                    sys.exit(f"{sp}: legend '{k}': no library material '{tok}'. See materials/library/ (vsmat.py library)")
                toks += lib[tok[1:]][0].split()
                if refs is not None:
                    refs.setdefault(k, []).append(tok[1:])
            else:
                toks.append(tok)
        for tok in toks:
            if tok[0] == "c":  # this entry's colour, three numbers, linear Rec.709: c0.9,0.514,0.047
                try:
                    rgb = [float(n) for n in tok[1:].split(",")]
                except ValueError:
                    rgb = []
                if len(rgb) != 3:
                    sys.exit(f"{sp}: legend '{k}': c takes three numbers, red, green and blue in linear Rec.709, "
                             f"as c0.9,0.514,0.047")
                vals["c"] = rgb
                continue
            if tok[0] not in vals:
                sys.exit(f"{sp}: legend '{k}': unknown token '{tok}'")
            vals[tok[0]] = float(tok[1:])
        if vals["r"] is None:
            sys.exit(f"{sp}: legend '{k}' has no roughness")
        if not all(0 <= vals[c] <= 1 for c in "rmetf") or not 0.25 <= vals["g"] <= 8 or not 0 <= vals["s"] <= 2 or not 0 <= vals["a"] <= 1:
            sys.exit(f"{sp}: legend '{k}': r m e t f must be within 0..1, g within 0.25..8, s within 0..2")
        if vals["o"] is not None and not 0 <= vals["o"] <= 1:
            sys.exit(f"{sp}: legend '{k}': o (the shipped alpha) must be within 0..1")
        if vals["k"] is not None and not 500 <= vals["k"] <= 40000:
            sys.exit(f"{sp}: legend '{k}': k (the entry's colour temperature) must be within 500..40000 K")
        if vals["c"] is not None and (vals["k"] is not None or min(vals["c"]) < 0 or not 0 < max(vals["c"]) <= KELVIN_PEAK):
            sys.exit(f"{sp}: legend '{k}': c (the entry's colour) needs channels from 0 with the brightest over 0 and at most "
                     f"{KELVIN_PEAK}, the dielectric ceiling, and not with a k")
        legend[k] = vals
    return legend


# ---------------------------------------------------------------- build

METAL_KNEE = 0.8


def metal_shoulder(v):
    """Identity up to METAL_KNEE, then a smooth roll-off that approaches 1.0 and never reaches it (slope 1 at the knee)."""
    if v <= METAL_KNEE:
        return v
    return METAL_KNEE + (1 - METAL_KNEE) * (1 - math.exp(-(v - METAL_KNEE) / (1 - METAL_KNEE)))


def metal_roll(rgb, gain):
    """A metal texel times gain, its brightest channel through metal_shoulder and the others scaled with it (hue kept)."""
    m = max(rgb) * gain
    if m <= 1e-6:
        return [0.0, 0.0, 0.0]
    k = gain * metal_shoulder(m) / m
    return [c * k for c in rgb]


def parse_round(value, size, key, sp, warns=None, wrap=True):
    """round_columns / round_rows -> (degrees, period in texels or None, offset in texels).

    `<degrees>` is one cylinder across the tile (period None: the original formula, unchanged). After the degrees,
    `x<N>` puts N cylinders side by side across the tile (period = size / N), or `period <P>` one every P texels;
    `offset <O>` moves where the first one starts (default 0), in texels, fractions allowed.

    >>> parse_round(None, 32, "round_columns", "s"), parse_round("25", 32, "round_columns", "s")
    ((0.0, None, 0.0), (25.0, None, 0.0))
    >>> parse_round("15 x2", 32, "round_columns", "s"), parse_round("15 period 16 offset -0.5", 32, "round_columns", "s")
    ((15.0, 16.0, 0.0), (15.0, 16.0, -0.5))
    """
    if value is None:
        return 0.0, None, 0.0
    toks = str(value).split()
    form = (f"{key} = <degrees> [x<N> | period <texels>] [offset <texels>], e.g. '{key} = 15 x2' for two "
            f"cylinders side by side")
    try:
        deg = float(toks[0])
        period = offset = None
        i = 1
        while i < len(toks):
            t = toks[i].lower()
            if re.fullmatch(r"x\d+", t) and period is None:
                n = int(t[1:])
                if n < 1:
                    raise ValueError
                period, i = size / n, i + 1
            elif t == "period" and period is None and i + 1 < len(toks):
                period, i = float(toks[i + 1]), i + 2
                if period < 2:
                    raise ValueError
            elif t == "offset" and offset is None and i + 1 < len(toks):
                offset, i = float(toks[i + 1]), i + 2
            else:
                raise ValueError
    except (ValueError, IndexError):
        sys.exit(f"{sp}: {key} = {value}: expected {form}")
    if offset is not None and period is None:
        period = float(size)  # an offset alone: one cylinder per tile, moved
    if period is not None and wrap and warns is not None and abs(size / period - round(size / period)) > 1e-6:
        warns.append(f"{key}: a period of {period:g} texels does not divide the tile's {size}, so the cylinders "
                     f"do not line up across the tile edge")
    return deg, period, float(offset or 0)


def blackbody_rec709(kelvin):
    """A blackbody's colour as linear Rec.709 RGB, brightest channel 1: Planck against the Wyman-Sloan-Shirley fit of the
    CIE 1931 observer, as src/VsRtx.Capture/Blackbody.cs does for emissiveKelvin, then XYZ to Rec.709 and clamped at 0
    (below about 1,900 K the locus leaves sRGB, and a texel cannot follow it there)."""
    def lobe(nm, mean, below, above):
        t = (nm - mean) / (below if nm < mean else above)
        return math.exp(-0.5 * t * t)
    X = Y = Z = 0.0
    for nm in range(360, 831):
        m = nm * 1e-9
        b = 1.0 / (m ** 5 * (math.exp(1.438776877e-2 / (m * kelvin)) - 1.0))
        X += b * (1.056 * lobe(nm, 599.8, 37.9, 31.0) + 0.362 * lobe(nm, 442.0, 16.0, 26.7) - 0.065 * lobe(nm, 501.1, 20.4, 26.2))
        Y += b * (0.821 * lobe(nm, 568.8, 46.9, 40.5) + 0.286 * lobe(nm, 530.9, 16.3, 31.1))
        Z += b * (1.217 * lobe(nm, 437.0, 11.8, 36.0) + 0.681 * lobe(nm, 459.0, 26.0, 13.8))
    rgb = [max(0.0, 3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z),
           max(0.0, -0.9692660 * X + 1.8760108 * Y + 0.0415560 * Z),
           max(0.0, 0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z)]
    top = max(rgb)
    return [c / top for c in rgb]


# A `k` entry's base colour: its blackbody colour with the brightest channel here, the dielectric ceiling.
KELVIN_PEAK = 0.9

# Art-coloured emitters: each texture's emitters' mean base luminance, from its build, for its pack emissiveNits
# (sheet_scalars). Floored, so that near-black art is not lifted without limit.
ART_LUMINANCE = {}
ART_LUMINANCE_FLOOR = 0.02


def build_one(tex, quiet=False):
    tex, path = find_texture(tex)
    sp = sheet_path(tex)
    if not sp.exists():
        sys.exit(f"no sheet: {sp} (run init)")
    head, sec = parse_sheet(sp)
    refs = {}
    legend = parse_legend(sec.get("legend", []), sp, refs, head.get("rock"))
    src = Image.open(path).convert("RGBA")
    w, h = src.size
    base = src.load()
    errors, warns = [], []

    def grid(name, required=True):
        rows = sec.get(name)
        if not rows:
            if required:
                errors.append(f"[{name}] missing")
            return None
        if len(rows) != h or any(len(r) != w for r in rows):
            bad = next((i + 1 for i, r in enumerate(rows) if len(r) != w), None)
            errors.append(f"[{name}] must be {h} rows of {w} chars (got {len(rows)} rows"
                          + (f", row {bad} has {len(rows[bad - 1])} chars)" if bad else ")"))
            return None
        return rows

    surf, hgt, nrm = grid("surface"), grid("height"), grid("normal", required=False)
    if errors:
        return report(tex, errors, warns, quiet)

    overlay = str(head.get("overlay", "")).lower() in ("true", "yes", "1")
    cover = cover_threshold(path, overlay, head.get("class") == "glass")
    covered = [[base[x, y][3] >= cover for x in range(w)] for y in range(h)]
    wrap = head.get("tile", "wrap") == "wrap"
    strength = float(head.get("normal_strength", 1.0))
    tilt = math.radians(float(head.get("tilt", 25)))
    round_c, period_c, offset_c = parse_round(head.get("round_columns"), w, "round_columns", sp, warns, wrap)
    round_r, period_r, offset_r = parse_round(head.get("round_rows"), h, "round_rows", sp, warns, wrap)
    cls = head.get("class", "")

    H = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            c = hgt[y][x]
            if c == EMPTY or not covered[y][x]:
                continue
            if c not in "012345678":
                errors.append(f"[height] row {y + 1} col {x + 1}: '{c}' is not 0-8")
                continue
            H[y][x] = (int(c) - 4) * 0.5  # texels
            if surf[y][x] not in legend and surf[y][x] != EMPTY:
                errors.append(f"[surface] row {y + 1} col {x + 1}: '{surf[y][x]}' is not in the legend")
    # a texel the base covers must say what it is made of: a '.' here means the sheet was written
    # against a different coverage threshold (contract 1.3 gives overlays their own)
    miss = [(x, y) for y in range(h) for x in range(w) if covered[y][x] and (surf[y][x] == EMPTY or hgt[y][x] == EMPTY)]
    if miss:
        x, y = miss[0]
        errors.append(f"{len(miss)} covered texels are '.' in [surface] or [height], first at row {y + 1} col {x + 1}. "
                      f"This sheet was written for a coverage threshold other than this texture's ({cover}/255): "
                      f"re-scaffold with `init {tex} --force" + (" --overlay" if overlay else "") + "` and re-author")
    if errors:
        return report(tex, errors[:12], warns, quiet)

    def hat(x, y, x0, y0):
        if wrap:
            x, y = x % w, y % h
        elif not (0 <= x < w and 0 <= y < h):
            return H[y0][x0]
        if covered[y][x]:
            return H[y][x]
        return 0.0 if overlay else H[y0][x0]  # an overlay sits on a host surface at height 4; a cutout's edge is air

    # de-lit base colour: per legend key, flatten luminance toward the key's mean (f) and apply gain (g)
    lin = [[[srgb_to_lin(c) for c in base[x, y][:3]] for x in range(w)] for y in range(h)]
    lum_of = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    degrade = False
    for axis in ("columns", "rows"):
        amount = float(head.get(f"delight_{axis}", 0))
        if amount <= 0:
            continue
        # painted directional shading (the cylinder gradient that makes a cube log look round, a top-lit wash):
        # divide out the broad luminance profile along this axis, by `amount`, keeping hue and local detail
        L = [[lum_of(lin[y][x]) if covered[y][x] else None for x in range(w)] for y in range(h)]
        prof = axis_profile(L, axis, wrap)
        good = [p for p in prof if p]
        mean = sum(good) / len(good) if good else 0
        for y in range(h):
            for x in range(w):
                p = prof[x if axis == "columns" else y]
                if covered[y][x] and p and mean:
                    k = (mean / max(p, 1e-4)) ** amount
                    keep = max(0.5, k ** -0.33) if k > 1 else 1.0
                    Lk = lum_of(lin[y][x]) * k
                    lin[y][x] = [min(1.0, max(0.0, Lk + (c * k - Lk) * keep)) for c in lin[y][x]]
        degrade = True
    sums = {}
    for y in range(h):
        for x in range(w):
            if covered[y][x]:
                t = sums.setdefault(surf[y][x], [0.0, 0])
                t[0] += lum_of(lin[y][x]); t[1] += 1
    relit = degrade or any(legend[k]["g"] != 1 or legend[k]["f"] > 0 or legend[k]["s"] != 1 for k in sums)
    if relit:
        for y in range(h):
            for x in range(w):
                if covered[y][x]:
                    v = legend[surf[y][x]]
                    L = max(1e-5, lum_of(lin[y][x]))
                    mean = sums[surf[y][x]][0] / sums[surf[y][x]][1]
                    k = (L * (1 - v["f"]) + mean * v["f"]) * v["g"] / L
                    scaled = [c * k for c in lin[y][x]]
                    grey = lum_of(scaled)  # s: saturation about the texel's own luminance
                    # a metal is not clipped here: the texture's one metal gain below brings it back under 1.0 whole,
                    # so an old g that overshoots cannot flatten the highlights
                    top = 1.0 if v["m"] < 0.5 else 8.0
                    lin[y][x] = [min(top, max(0.0, grey + (c - grey) * v["s"])) for c in scaled]

    # Energy range (contract rule 6, 1.11). Per legend key, RGB scaled with luminance so hue and the texel pattern
    # survive.
    # Dielectrics keep the art as painted (1.14). Until 2026-10-08 a texture whose dielectric mean was under 0.04 was
    # scaled up to it, because a path tracer has no ambient term and the average exposure meter brought dark scenes
    # back to grey; the incident meter and the dark-sheen fade answer both now, and the floor was lifting basalt,
    # bookshelves, clay bricks and 550 others up to 2x past vanilla (Chris). A sheet may still ask for a floor with
    # `albedo_floor`. Library `a` targets do not apply to dielectrics: lifting everything under a flat target made soils
    # and wood pale and dry (Chris, 2026-09-27). `soft_floor = K` lifts to max(mean, 0.04 + K x mean) where a sheet asks.
    # Metals keep the art too (1.12): the texture's metal texels are scaled together, by ONE gain, until their mean
    # reaches the library targets (`a`, about 0.52); painted darks stay dark. Until 2026-09-28 each entry's darkest
    # texels went to F0 0.5 by a gain and an offset, which collapsed the luminance tiers of a metal onto one another and
    # left the median metal texture with 42% of vanilla's contrast (Chris: "lost a lot of their contrast and detail").
    # Both keep the brightest texels (99th percentile) under the ceiling: 0.9 dielectric (unless the texture is
    # tinted at run time), 1.0 metal.
    tinted = str(head.get("tinted", "")).lower() in ("true", "yes", "1") or any(v["t"] > 0 for v in legend.values())
    # soft_floor = K: in place of the library's flat targets, each dielectric entry rises to max(mean, 0.04 + K x mean).
    # At and above 0.04 / (1 - K) the art is left exactly as painted, and darker art rises gently in its own order, so
    # rich soils keep their depth and their differences instead of all landing on one target (Chris, 2026-09-27).
    soft = head.get("soft_floor")
    try:
        soft = float(soft) if soft is not None else None
    except ValueError:
        sys.exit(f"{sp}: soft_floor must be a number between 0 and 1")
    if soft is not None and not 0.0 <= soft < 1.0:
        sys.exit(f"{sp}: soft_floor must be a number between 0 and 1")
    groups = {}
    for y in range(h):
        for x in range(w):
            if covered[y][x]:
                groups.setdefault(surf[y][x], []).append(lum_of(lin[y][x]))
    # A floor, where a sheet asks for one, is on the whole texture's dielectric mean, by ONE gain: a dark seam inside a
    # plank is its own legend entry, and lifting it on its own greyed the seams and flattened the planks (2026-09-27).
    diel = [l for k, ls in groups.items() if legend[k]["m"] < 0.5 for l in ls]
    diel_mean = sum(diel) / len(diel) if diel else 0.0
    # albedo_floor = X (0 to 0.04): a material darker than X on average is scaled up to it. None by default.
    try:
        diel_floor = float(head.get("albedo_floor", 0.0))
    except ValueError:
        sys.exit(f"{sp}: albedo_floor must be a number between 0 and 0.04")
    if not 0.0 <= diel_floor <= 0.04:
        sys.exit(f"{sp}: albedo_floor must be a number between 0 and 0.04")
    diel_gain = diel_floor / diel_mean if 1e-4 < diel_mean < diel_floor else 1.0
    # Metals: ONE gain for all the texture's metal texels, so its tiers (sheet and sheet-bright, a body's dark to light
    # entries) keep the steps the artist painted between them.
    metal_sets = {"metal": [k for k in groups if legend[k]["m"] >= 0.5]} if any(legend[k]["m"] >= 0.5 for k in groups) else {}
    # The gain takes the mean towards the target, but no further than puts the brightest channel of the brightest 5% of
    # texels at 1.0: those few roll off smoothly above METAL_KNEE (a metal's painted glints are painted specular, which
    # the tracer makes for real), and everything else keeps the painted proportions. Saturated dark art (oxidised
    # copper) therefore lands under the target rather than bleaching. An old `g` that overshoots comes back down.
    metal_gain = {}
    for name, keys in metal_sets.items():
        rgbs = [lin[y][x] for y in range(h) for x in range(w) if covered[y][x] and surf[y][x] in keys]
        m_mean = sum(lum_of(c) for c in rgbs) / len(rgbs)
        if m_mean <= 1e-4:
            continue
        m_target = sum(legend[k]["a"] * len(groups[k]) for k in keys) / len(rgbs)
        peaks = sorted(max(c) for c in rgbs)
        p95 = peaks[min(len(peaks) - 1, len(peaks) * 95 // 100)]
        gain = min(max(1.0, m_target / m_mean), 1.0 / max(p95, 1e-5))
        after = sum(lum_of(metal_roll(c, gain)) for c in rgbs) / len(rgbs)
        if after < min(0.3, 0.75 * m_target):  # short of what the sheet asked for, not of a fixed figure
            warns.append(f"metal mean F0 is {after:.2f}: its brightest texels hold the gain down. Flatten (f) the "
                         f"highlight entries if they are painted shine")
        for k in keys:
            metal_gain[k] = gain
    lifts = {}
    for key, ls in groups.items():
        v = legend[key]
        metal = v["m"] >= 0.5
        floor, ceil = (0.5, 1.0) if metal else (0.04, None if tinted else 0.9)
        ls = sorted(ls)
        n = len(ls)
        mean, lo, hi = sum(ls) / n, ls[n // 100], ls[min(n - 1, n - 1 - n // 100)]
        if mean <= 1e-4:  # pure black art (a decal drawn only in alpha): the target is the colour
            lifts[key] = (0.0, max(v["a"], floor * 1.2))
            continue
        if not metal:
            A, B = (max(mean, floor + soft * mean) / mean if soft is not None else diel_gain), 0.0
            if ceil is not None and A * hi > ceil:
                A = min(A, ceil / max(hi, 1e-5))
            if abs(A - 1.0) > 1e-3:
                lifts[key] = (A, B)
            continue
        A, B = metal_gain.get(key, 1.0), 0.0
        if abs(A - 1.0) > 1e-3 or max(max(c) for c in [lin[y][x] for y in range(h) for x in range(w)
                                                            if covered[y][x] and surf[y][x] == key]) > METAL_KNEE:
            lifts[key] = (A, B)
    if lifts:
        relit = True
        for y in range(h):
            for x in range(w):
                if covered[y][x] and surf[y][x] in lifts:
                    A, B = lifts[surf[y][x]]
                    L = lum_of(lin[y][x])
                    L1 = A * L + B if A else B
                    if legend[surf[y][x]]["m"] >= 0.5 and A:
                        # a metal: a pure gain, the few brightest rolled off under 1.0 with their hue kept
                        lin[y][x] = metal_roll(lin[y][x], A)
                        continue
                    if L > 1e-4 and A:
                        # a big lift multiplies the chroma of near-black art along with its luminance, and 8-bit
                        # noise in dark texels turns vivid: pull saturation back as the lift grows
                        keep = max(0.5, (L1 / L) ** -0.33) if L1 > L else 1.0
                        lin[y][x] = [min(1.0, max(0.0, L1 + (c * L1 / L - L1) * keep)) for c in lin[y][x]]
                    else:  # a pure black texel has no hue to scale: neutral grey at the target
                        lin[y][x] = [min(1.0, L1)] * 3

    # Per-entry colour, a temperature (`k`) or a colour given (`c`): the renderer emits a texture's own base colour
    # wherever the texture has no emissive_kelvin or emissive_color of its own (contract, "Emission"), so such an entry
    # ships its colour as its base colour, and its mask is raised by 1/sqrt(luminance of that colour) so that `e` keeps
    # meaning e^2 x emissive_nits of emitted luminance. One sheet can then hold flames of different colours. `c` is for
    # a colour no blackbody has: the oil lamp's flame, the amber of the fire drawing's own (decision 0033).
    kelvin_lum = {}
    for key in {surf[y][x] for y in range(h) for x in range(w) if covered[y][x]}:
        kv = legend[key]["k"]
        cv = legend[key]["c"]
        if kv is None and cv is None:
            continue
        if "emissive_kelvin" in head or "emissive_color" in head:
            errors.append(f"legend '{key}' has its own k or c, but the header's emissive_kelvin or emissive_color colours "
                          f"the whole texture and would override it: take it out of the header")
            continue
        if legend[key]["e"] <= 0:
            warns.append(f"legend '{key}': k or c on an entry that does not emit does nothing but recolour its base")
        colour = list(cv) if cv is not None else [c * KELVIN_PEAK for c in blackbody_rec709(kv)]
        kelvin_lum[key] = lum_of(colour)
        for y in range(h):
            for x in range(w):
                if covered[y][x] and surf[y][x] == key:
                    lin[y][x] = list(colour)
        relit = True

    def mask_of(key):
        v = legend[key]
        if key not in kelvin_lum or v["e"] <= 0:
            return v["e"]
        return v["e"] / math.sqrt(kelvin_lum[key])

    for key in kelvin_lum:
        if mask_of(key) > 1 + 1e-6:
            at = f"k{legend[key]['k']:g}" if legend[key]["k"] is not None else "its c"
            errors.append(f"legend '{key}': e{legend[key]['e']:g} at {at} needs a mask of "
                          f"{mask_of(key):.2f}, over 1 (its colour's luminance is {kelvin_lum[key]:.2f}): lower e to "
                          f"{math.sqrt(kelvin_lum[key]):.2f} or less and raise emissive_nits")

    # An art-coloured emitter's nits as luminance (decision 0024). Where a texture has no emissive_kelvin or
    # emissive_color and no `k` entry, the renderer emits each texel's own base colour times mask^2 x emissiveNits, so a
    # dark red flame emits a small share of its nits (a torch's 8.5 %). The pack's emissiveNits is therefore the sheet's
    # emissive_nits over the emitters' mean base luminance, weighted as they emit (mask squared): the sheet's figure is
    # then the luminance the flame emits on average, and the art's own light and dark inside it stay.
    art = [(legend[surf[y][x]]["e"] ** 2, lum_of([min(c, 0.9) for c in lin[y][x]]))
           for y in range(h) for x in range(w) if covered[y][x] and legend[surf[y][x]]["e"] > 0]
    if art and not kelvin_lum and "emissive_kelvin" not in head and "emissive_color" not in head:
        weight = sum(wt for wt, _ in art)
        mean = sum(wt * y for wt, y in art) / weight if weight > 0 else 1.0
        if mean < ART_LUMINANCE_FLOOR:
            warns.append(f"the emitters' art is very dark (mean luminance {mean:.3f}): emissive_nits is reached only "
                         f"down to {ART_LUMINANCE_FLOOR}; give the sheet an emissive_kelvin or a `k` instead")
        ART_LUMINANCE[tex] = max(mean, ART_LUMINANCE_FLOOR)
    else:
        ART_LUMINANCE.pop(tex, None)

    n_img = Image.new("RGBA", (w, h))
    m_img = Image.new("RGBA", (w, h))
    N = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]
    clamped = halfmetal = emissive = transl = 0
    min_z = math.cos(math.radians(60))
    slopes, sx_sum, sy_sum, s_n = {}, 0.0, 0.0, 0
    for y in range(h):
        for x in range(w):
            if covered[y][x] and (not nrm or nrm[y][x] == EMPTY):
                ddx = (hat(x + 1, y, x, y) - hat(x - 1, y, x, y)) / 2
                ddy = (hat(x, y + 1, x, y) - hat(x, y - 1, x, y)) / 2  # image y is down
                slopes[(x, y)] = (-ddx * strength, ddy * strength)
                sx_sum += -ddx * strength; sy_sum += ddy * strength; s_n += 1
    # a texture's normals should average straight up: a lean lights the whole face as if the wall were tilted,
    # and on an overlay it shows as a seam against the rock round it
    lean_x, lean_y = (sx_sum / s_n, sy_sum / s_n) if s_n else (0.0, 0.0)
    for y in range(h):
        for x in range(w):
            if not covered[y][x]:
                n_img.putpixel((x, y), (128, 128, 255, 128))
                m_img.putpixel((x, y), (255, 0, 0, 255))
                continue
            a = nrm[y][x] if nrm else EMPTY
            if a in ARROWS:
                dx, dy = ARROWS[a]
                l = math.hypot(dx, dy)
                nx, ny, nz = dx / l * math.sin(tilt), dy / l * math.sin(tilt), math.cos(tilt)
            elif a == EMPTY:
                nx, ny, nz = slopes[(x, y)][0] - lean_x, slopes[(x, y)][1] - lean_y, 1.0
                if round_c:  # a cylinder across the columns: the normal leans outward towards each edge
                    if period_c is None:
                        nx += math.tan(math.radians(((x + 0.5) / w * 2 - 1) * round_c))
                    else:  # several side by side, one every period_c texels from offset_c
                        nx += math.tan(math.radians((((x + 0.5 - offset_c) % period_c) / period_c * 2 - 1) * round_c))
                if round_r:
                    if period_r is None:
                        ny -= math.tan(math.radians(((y + 0.5) / h * 2 - 1) * round_r))
                    else:
                        ny -= math.tan(math.radians((((y + 0.5 - offset_r) % period_r) / period_r * 2 - 1) * round_r))
                l = math.sqrt(nx * nx + ny * ny + nz * nz)
                nx, ny, nz = nx / l, ny / l, nz / l
            else:
                errors.append(f"[normal] row {y + 1} col {x + 1}: '{a}' is not . ^ v < > q e z c")
                continue
            if nz < min_z:  # contract: at most 60 degrees of tilt
                clamped += 1
                s = math.sqrt((1 - min_z * min_z) / max(1e-9, nx * nx + ny * ny))
                nx, ny, nz = nx * s, ny * s, min_z
            N[y][x] = (nx, ny, nz)
            enc = lambda v: max(0, min(255, round(v * 127) + 128))
            n_img.putpixel((x, y), (enc(nx), enc(ny), enc(nz), max(0, min(255, round((H[y][x] / 4 + 0.5) * 255)))))
            v = legend[surf[y][x]]
            halfmetal += 0.1 < v["m"] < 0.9
            emissive += v["e"] > 0
            transl += v["t"] > 0
            m_img.putpixel((x, y), (round(v["r"] * 255), round(v["m"] * 255), round(min(1.0, mask_of(surf[y][x])) * 255),
                                    round((1 - v["t"]) * 255)))
            if v["m"] < 0.1 and max(lin[y][x]) > 0.9:
                warns.append(("bright", None))
    if errors:
        return report(tex, errors[:12], warns, quiet)

    n_cov = sum(map(sum, covered))
    bright = sum(1 for wv in warns if isinstance(wv, tuple) and wv[0] == "bright")
    warns = [wv for wv in warns if not isinstance(wv, tuple)]
    if bright > 0.05 * n_cov:
        warns.append(f"{bright} dielectric texels are above 0.9 linear: lower g")
    if halfmetal > 0.03 * n_cov:
        warns.append(f"{halfmetal} texels have intermediate metalness: a texel is metal or it is not")
    if clamped:
        warns.append(f"{clamped} normals exceeded 60 degrees and were clamped: lower normal_strength or the height steps")
    if transl and cls not in ("cutout", "thin", "glass") and n_cov == w * h:
        warns.append("translucency is only evaluated for cutout and thin classes (and, in glass, marks a scattering texel)")
    used_h = {c for row in hgt for c in row if c != EMPTY}
    used_k = {c for row in surf for c in row if c != EMPTY}
    heavy = sorted(k for k in used_k if k in legend and legend[k]["f"] > 0.1 + 1e-9)
    if heavy:
        warns.append(f"legend {', '.join(heavy)} flatten more than 0.1: that erases the art's painted light and dark "
                     f"(contract 1.14). Keep f at 0.1 or less")
    if len(used_h) <= 1 and not nrm and emissive < 0.5 * n_cov:  # flames are legitimately flat
        warns.append("height grid is completely flat: no texel is a facet. Only glass, liquid and the like should be (skill: 'Every texture needs texels')")
    if len({(legend[k]["r"], legend[k]["m"], legend[k]["e"], legend[k]["t"]) for k in used_k if k in legend}) <= 1 and n_cov > 64:
        warns.append("one finish across the whole texture: tie a second finish to visible structure")
    loose = [k for k in legend if k not in refs and any(k in row for row in surf)]
    if loose:
        warns.append(f"legend {', '.join(loose)} not from the material library: reference an @entry, or add one to materials/library/")
    if emissive and "emissive_nits" not in head:
        warns.append("emissive texels but no emissive_nits in the header: emission needs an absolute luminance")
    if "emissive_color" in head and "emissive_kelvin" in head:
        errors.append("give emissive_color or emissive_kelvin, not both")
    if head.get("status", "draft") == "draft":
        warns.append("status = draft: set status = done once the review image looks right")
    if any("TODO" in str(v) for v in head.values()):
        warns.append("notes still say TODO")

    out_base = src
    reopaque = any(v["o"] is not None for v in legend.values())
    # ship_alpha = cutout: ship exactly the cutout the sheet describes, alpha 255 where covered and 0 elsewhere. For
    # textures the game blends in the transparent pass that are really cutouts (cobwebs), which the tracer would
    # otherwise draw as clear glass panes.
    cut = head.get("ship_alpha") == "cutout"
    if head.get("ship_alpha") not in (None, "cutout"):
        errors.append("ship_alpha can only be 'cutout'")
    if relit or reopaque or cut:
        out_base = src.copy()
        ob = out_base.load()
        for y in range(h):
            for x in range(w):
                if covered[y][x]:
                    rgb = tuple(lin_to_srgb(c) for c in lin[y][x]) if relit else ob[x, y][:3]
                    o = legend[surf[y][x]]["o"]  # o: this entry's shipped alpha; o1 is an opaque surface in the glass rule
                    ob[x, y] = (*rgb, 255 if cut else ob[x, y][3] if o is None else round(o * 255))
                elif cut:
                    ob[x, y] = (*ob[x, y][:3], 0)

    out = maps_dir(head.get("domain", default_domain()))
    (out / tex).parent.mkdir(parents=True, exist_ok=True)
    n_img.save(out / (tex + "_n.png"))
    m_img.save(out / (tex + "_m.png"))
    if out_base is not src:
        out_base.save(out / base_name(tex))
    elif (out / base_name(tex)).exists():
        # an older build wrote a base colour this sheet no longer changes (contracts 1.11 and 1.13 stopped lifting
        # most dark art): left behind, the game kept drawing the old lifted colour (devastation rock, 2026-10-02)
        (out / base_name(tex)).unlink()
    if workspace():
        # a kit project takes a texture's scalars (glow and the like) from a .material.json beside its images; this
        # repo's pack collects them in generated.json at `build --all`
        rules = out / (tex + ".material.json")
        scalars = sheet_scalars(head, ART_LUMINANCE.get(tex))
        if scalars:
            rules.write_text(json.dumps(scalars, indent=2) + "\n", encoding="utf-8")
        elif rules.exists():
            rules.unlink()
    review = render_review(out_base, N, H, legend, surf, covered, wrap, cover)
    rp = repo_root() / "materials" / "preview" / (tex.replace("/", "__") + "__review.png")
    rp.parent.mkdir(parents=True, exist_ok=True)
    review.save(rp)
    if not quiet:
        print(f"wrote {out / (tex + '_n.png')}\nwrote {out / (tex + '_m.png')}\nreview: {rp}")
    return report(tex, errors, warns, quiet)


def report(tex, errors, warns, quiet):
    for e in errors:
        print(f"ERROR  {tex}: {e}")
    for wv in warns:
        if not quiet or "draft" not in wv:
            print(f"warn   {tex}: {wv}")
    return not errors


def ggx(n, l, rough, f0, albedo, metal):
    v = (0.0, 0.0, 1.0)
    nl = max(0.0, sum(a * b for a, b in zip(n, l)))
    if nl <= 0:
        return (0.0, 0.0, 0.0)
    hv = [a + b for a, b in zip(l, v)]
    hl = math.sqrt(sum(c * c for c in hv))
    hv = [c / hl for c in hv]
    nh = max(0.0, sum(a * b for a, b in zip(n, hv)))
    vh = max(0.0, sum(a * b for a, b in zip(v, hv)))
    nv = max(1e-3, n[2])
    al = max(0.045, rough) ** 2
    d = al * al / (math.pi * ((nh * nh) * (al * al - 1) + 1) ** 2)
    k = al / 2
    g = (nl / (nl * (1 - k) + k)) * (nv / (nv * (1 - k) + k))
    out = []
    for c in range(3):
        f = f0[c] + (1 - f0[c]) * (1 - vh) ** 5
        spec = d * g * f / (4 * nl * nv)
        out.append((albedo[c] * (1 - metal) / math.pi + spec) * nl * math.pi)
    return out


def render_review(base_img, N, H, legend, surf, covered, wrap, cover=128):
    w, h = base_img.size
    base = base_img.load()
    lights = [("light from upper left", (-0.5, 0.5, 0.707)), ("grazing light from the right", (0.94, -0.1, 0.33)),
              ("grazing light from below", (0.1, -0.94, 0.33))]
    flat = Image.new("RGB", (w, h), (20, 0, 30))
    flat.paste(base_img.convert("RGB"), mask=base_img.split()[3].point(lambda a: 255 if a >= cover else 0))
    panels = [flat]
    for _, l in lights:
        ln = math.sqrt(sum(c * c for c in l))
        l = tuple(c / ln for c in l)
        img = Image.new("RGB", (w, h), (0, 0, 0))
        for y in range(h):
            for x in range(w):
                if not covered[y][x]:
                    img.putpixel((x, y), (20, 0, 30))
                    continue
                v = legend[surf[y][x]]
                alb = [min(0.9, srgb_to_lin(c)) for c in base[x, y][:3]]
                f0 = [0.04 * (1 - v["m"]) + a * v["m"] for a in alb]
                rgb = ggx(N[y][x], l, v["r"], f0, alb, v["m"])
                img.putpixel((x, y), tuple(lin_to_srgb(c * 0.9 + a * 0.04 + a * v["e"] ** 2 * 2) for c, a in zip(rgb, alb)))
        panels.append(img)

    def chan(fn):
        img = Image.new("RGB", (w, h), (20, 0, 30))
        for y in range(h):
            for x in range(w):
                if covered[y][x]:
                    img.putpixel((x, y), fn(x, y))
        return img

    g = lambda t: (round(t * 255),) * 3
    panels += [chan(lambda x, y: g(legend[surf[y][x]]["r"])),
               chan(lambda x, y: (255, 200, 60) if legend[surf[y][x]]["m"] >= 0.5 else (40, 40, 40)),
               chan(lambda x, y: (round(255 * legend[surf[y][x]]["e"]), round(120 * legend[surf[y][x]]["t"]) + 20, round(255 * legend[surf[y][x]]["t"]))),
               chan(lambda x, y: g(H[y][x] / 4 + 0.5)),
               chan(lambda x, y: tuple(max(0, min(255, round(c * 127) + 128)) for c in N[y][x]))]
    names = ["base colour (as shipped to the renderer)"] + [n for n, _ in lights] + [
        "roughness (white = rough)", "metal (yellow)", "emissive (red) / translucent (blue)",
        "height (white = raised)", "normal"]
    from PIL import ImageDraw
    cell, cols, pad, lab = 256, 3, 8, 14
    rows = -(-len(panels) // cols)
    sheet = Image.new("RGB", (cols * (cell + pad) + pad, rows * (cell + pad + lab) + pad), (60, 60, 60))
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(panels):
        if wrap and max(w, h) <= 64:  # show 2x2 so seams and repetition are visible
            t = Image.new("RGB", (w * 2, h * 2))
            for ox in (0, w):
                for oy in (0, h):
                    t.paste(p, (ox, oy))
            p = t
        k = max(1, cell // max(p.size))
        p = p.resize((p.width * k, p.height * k), Image.Resampling.NEAREST)
        x0, y0 = pad + (i % cols) * (cell + pad), pad + (i // cols) * (cell + pad + lab)
        draw.text((x0, y0), names[i], fill=(230, 230, 230))
        sheet.paste(p, (x0, y0 + lab))
    return sheet


def cmd_build(a):
    if a.all:
        src = repo_root() / "materials" / "src"
        ok = n = 0
        scalars = {}
        for sp in sorted(src.rglob("*.mat")):
            domain = sp.relative_to(src).parts[0]
            tex = sp.relative_to(src / domain).with_suffix("").as_posix()
            n += 1
            ok += build_one(tex, quiet=True)
            head, _ = parse_sheet(sp)
            s = sheet_scalars(head, ART_LUMINANCE.get(tex))
            if s:
                scalars.setdefault(domain, {})[tex] = s
        for domain, mats in scalars.items():
            if workspace():
                continue   # each texture's .material.json was written with its maps
            p = pack_dir(domain) / "materials" / "generated.json"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"contract": "1.1", "materials": mats}, indent=2) + "\n", encoding="utf-8")
        print(f"{ok} of {n} sheets built without errors")
        sys.exit(0 if ok == n else 1)
    if not a.texture:
        sys.exit("give a texture or --all")
    sys.exit(0 if build_one(a.texture) else 1)


def sheet_scalars(head, art=None):
    """The pack's scalars for a sheet. `art`: its art-coloured emitters' mean base luminance (ART_LUMINANCE), by which
    the pack's emissiveNits is the sheet's emissive_nits divided, so the sheet's figure is the luminance emitted."""
    s = {k: head[k] for k in ("class",) if k in head}
    for k1, k2 in (("emissive_nits", "emissiveNits"), ("emissive_kelvin", "emissiveKelvin"),
                   ("emissive_ref_level", "emissiveRefLevel"), ("ior", "ior")):
        if k1 in head:
            s[k2] = float(head[k1])
    if art and "emissiveNits" in s:
        s["emissiveNits"] = round(s["emissiveNits"] / art, 1)
    if "emissive_color" in head:
        s["emissiveColor"] = [float(v) for v in head["emissive_color"].split()]
    if "emissive_flicker" in head:
        amp, hz = head["emissive_flicker"].split()
        s["emissiveFlicker"] = {"amplitude": float(amp), "hz": float(hz)}
    return s


def cmd_viewer(a):
    import base64, contextlib, io
    uri = lambda p: "data:image/png;base64," + base64.b64encode(Path(p).read_bytes()).decode()
    src = repo_root() / "materials" / "src"
    entries = []
    prefix, folder = norm_prefix(a.prefix)
    for sp in sorted(src.rglob("*.mat")):
        domain = sp.relative_to(src).parts[0]
        tex = sp.relative_to(src / domain).with_suffix("").as_posix()
        if prefix and not (tex.startswith(prefix + "/") if folder else tex.startswith(prefix)):
            continue
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ok = build_one(tex, quiet=True)
        msgs = [ln.split(": ", 1)[1] for ln in buf.getvalue().splitlines() if ": " in ln]
        if not ok:
            print(f"skipped (errors): {tex}: " + "; ".join(msgs))
            continue
        head, sec = parse_sheet(sp)
        _, orig = find_texture(tex)
        out = maps_dir(domain)
        w, h = Image.open(orig).size
        raw = {}
        for ln in sp.read_text(encoding="utf-8").splitlines():  # keep the legend comments for the viewer
            m = re.match(r"\s*(\S)\s*=\s*([^#]*?)\s*(?:#\s*(.*))?$", ln)
            if m and m.group(1) in dict(sec.get("legend", [])):
                raw.setdefault(m.group(1), (m.group(2), m.group(3) or ""))
        delit = out / base_name(tex)
        entries.append({"id": tex, "w": w, "h": h, "status": head.get("status", "draft"), "notes": head.get("notes", ""),
                        "scalars": sheet_scalars(head), "warnings": [m for m in msgs if "draft" not in m],
                        "legend": [{"key": k, "values": v, "comment": c} for k, (v, c) in raw.items()],
                        "library": {n: load_library()[n][0] for k in raw for n in re.findall(r"@([\w\-]+\.[\w\-]*\w)", raw[k][0]) if n in load_library()},
                        "surface": sec.get("surface", []), "base": uri(orig),
                        "delit": uri(delit) if delit.exists() else None,
                        "n": uri(out / (tex + "_n.png")), "m": uri(out / (tex + "_m.png"))})
    dest = repo_root() / "materials" / "preview" / "viewer"
    dest.mkdir(parents=True, exist_ok=True)
    import time
    here = Path(__file__).resolve().parent
    html = next(f for f in (here / "viewer.html", here.parent / "assets" / "viewer.html") if f.exists()).read_text(encoding="utf-8")
    (dest / "index.html").write_text(html.replace('src="data.js"', f'src="data.js?v={int(time.time())}"'), encoding="utf-8")
    (dest / "data.js").write_text("window.VSMAT = " + json.dumps(entries) + ";", encoding="utf-8")
    print(f"{len(entries)} textures -> {dest / 'index.html'}")
    print(f"serve it: python -m http.server 8765 --bind 127.0.0.1 --directory {dest}  then http://localhost:8765/#<texture>")


def cmd_library(a):
    lib = load_library()
    uses = {}
    src = repo_root() / "materials" / "src"
    for sp in src.rglob("*.mat"):
        for name in set(re.findall(r"@([\w\-]+\.[\w\-]*\w)", sp.read_text(encoding="utf-8"))):
            uses[name] = uses.get(name, 0) + 1
    for name, (toks, comment) in sorted(lib.items()):
        if a.filter in name or a.filter in comment:
            print(f"@{name:<34} {toks:<22} {uses.get(name, 0):4d} sheets   {comment}")
    for name in sorted(n for n in set(uses) - set(lib) if not n.startswith("rock.")):
        print(f"MISSING @{name}: used by {uses[name]} sheets but not in the library")


def _cov_lum(path):
    im = Image.open(path).convert("RGBA")
    px = list(im.getdata())
    return im.size, [luminance(p[:3]) if p[3] >= 128 else None for p in px]


def _corr(a, b):
    pr = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if len(pr) < 16:
        return 0.0
    n = len(pr)
    ma, mb = sum(x for x, _ in pr) / n, sum(y for _, y in pr) / n
    c = sum((x - ma) * (y - mb) for x, y in pr)
    va, vb = sum((x - ma) ** 2 for x, _ in pr), sum((y - mb) ** 2 for _, y in pr)
    return c / ((va * vb) ** 0.5 + 1e-12)


def _folder_textures(prefix):
    prefix = norm_prefix(prefix)[0]
    out = {}
    for base, _domain in asset_origins():
        d = base / prefix
        if d.is_dir():
            for p in sorted(d.rglob("*.png")):
                tex = p.relative_to(base).with_suffix("").as_posix()
                if not tex.endswith(("_n", "_m")):
                    out.setdefault(tex, p)
    return out


def _rock_of(tex):
    return re.sub(r"\d+$", "", tex.rsplit("/", 1)[1])


def cmd_drawings(a):
    """Vanilla recolours one painting per rock type (and per metal, per wood...). Trace each painting once."""
    a.folder = norm_prefix(a.folder)[0]
    texs = _folder_textures(a.folder)
    data = {t: _cov_lum(p) for t, p in texs.items()}
    groups = []
    for t, (sz, l) in data.items():
        for g in groups:
            if data[g[0]][0] == sz and _corr(data[g[0]][1], l) >= a.min_corr:
                g.append(t)
                break
        else:
            groups.append([t])
    kinds = load_rock_kinds()
    print(f"{len(texs)} textures under {a.folder}: {len(groups)} distinct drawings (correlation >= {a.min_corr})")
    for g in sorted(groups, key=len, reverse=True):
        done = [t for t in g if sheet_path(t).exists()]
        master = next((t for t in g if _rock_of(t) == "granite"), g[0])
        print(f"  {len(g):3d} recolours, {len(done):3d} with sheets   master: {master}"
              + ("" if _rock_of(master) in kinds else "   (name is not a rock kind)"))
        if a.verbose:
            print("        " + " ".join(t[len(a.folder):].lstrip("/") for t in g))


def cmd_clone(a):
    """Reuse a finished master's grids for every recolour of the SAME drawing, with that rock kind's finish."""
    master, mpath = find_texture(a.master)
    msheet = sheet_path(master)
    if not msheet.exists():
        sys.exit(f"no master sheet: {msheet}")
    text = msheet.read_text(encoding="utf-8")
    head, _ = parse_sheet(msheet)
    by_role = "@rock." in text
    if not by_role and not a.same_finish:
        sys.exit("the master uses no @rock.body / @rock.top / @rock.fleck roles, so every recolour would get the master's "
                 "exact finish. That is right for cuts whose finish is not the rock's own (sand, polished stone): "
                 "pass --same-finish to say so. Otherwise give the master 'rock = <name>' and write the stone by role")
    if by_role and "rock" not in head:
        sys.exit("the master uses @rock roles, so it needs 'rock = <name>' in its header")
    if head.get("status") != "done":
        sys.exit("finish and review the master first (status = done)")
    kinds = load_rock_kinds()
    msize, mlum = _cov_lum(mpath)
    folder = a.within or master.rsplit("/", 1)[0]
    # other finished masters in the folder: a recolour must match OUR master clearly better than any of them
    others = []
    for t in _folder_textures(folder):
        if t != master and sheet_path(t).exists():
            try:
                if "cloned_from" not in sheet_path(t).read_text(encoding="utf-8"):
                    others.append(_cov_lum(_folder_textures(folder)[t])[1])
            except OSError:
                pass
    made = skipped = 0
    for tex, p in _folder_textures(folder).items():
        if tex == master or (sheet_path(tex).exists() and not a.force):
            continue
        size, lum = _cov_lum(p)
        if size != msize:
            continue
        # A texel the recolour covers but the master does not has nothing to say in the master's grids,
        # so it would build as an error: never allow those. The other direction is harmless (the sheet
        # names a material for a texel this recolour leaves empty, and the build ignores it).
        if any(x is None and y is not None for x, y in zip(mlum, lum)):
            continue
        lost = sum(1 for x, y in zip(mlum, lum) if x is not None and y is None)
        if lost > max(2, a.coverage_slack * len(lum)):
            continue
        c = _corr(mlum, lum)
        if c < a.min_corr:
            continue
        rival = max((_corr(o, lum) for o in others), default=-1.0)
        if rival > c - a.margin:
            print(f"  skipped {tex}: matches this master at {c:.2f} but another master at {rival:.2f}; "
                  f"a different painting, or an ambiguous one: author it or clone it from the right master")
            skipped += 1
            continue
        rock = _rock_of(tex)
        if by_role and rock not in kinds and not a.same_finish:
            print(f"  skipped {tex}: '{rock}' is not in rock-kinds.tbl")
            skipped += 1
            continue
        out = re.sub(r"^texture = .*$", f"texture = {tex}", text, count=1, flags=re.M)
        stamp = f"cloned_from = {master} (luminance correlation {c:.2f})"
        if re.search(r"^rock = ", out, flags=re.M):
            out = re.sub(r"^rock = .*$", (f"rock = {rock}" + chr(10) + stamp) if rock in kinds else stamp, out, count=1, flags=re.M)
        else:
            out = re.sub(r"^(domain = .*)$", lambda m: m.group(1) + chr(10) + stamp, out, count=1, flags=re.M)
        out = re.sub(r"^cloned_from = .*\n(?=cloned_from)", "", out, flags=re.M)
        if not a.dry_run:
            sp = sheet_path(tex)
            sp.parent.mkdir(parents=True, exist_ok=True)
            sp.write_text(out, encoding="utf-8", newline="")
            ok = build_one(tex, quiet=True)
        print(f"  {'would clone' if a.dry_run else 'cloned'} {tex}  (corr {c:.2f}, rock {rock})"
              + ("   CHECK BY EYE: this rock can carry a coating (rust) the master does not have" if rock == "meteorite-iron" else ""))
        made += 1
    print(f"{made} recolours {'found' if a.dry_run else 'cloned and built'} from {master}; {skipped} skipped. "
          f"Open a few review images, above all the unusual rocks (obsidian, halite, chalk, marble, meteorite-iron).")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status"); s.add_argument("prefix", nargs="?", default=""); s.add_argument("-n", "--count", type=int, default=20); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("inspect"); s.add_argument("texture"); s.add_argument("--clusters", type=int, default=12); s.add_argument("--overlay", action="store_true", help="composited over a host texture: use the contract's relative coverage threshold"); s.add_argument("--glass", action="store_true", help="glass class: alpha selects what a texel is, so every non-absent texel counts"); s.set_defaults(fn=cmd_inspect)
    s = sub.add_parser("context"); s.add_argument("texture"); s.add_argument("--files", type=int, default=6); s.add_argument("--lines", type=int, default=14); s.set_defaults(fn=cmd_context)
    s = sub.add_parser("init"); s.add_argument("texture"); s.add_argument("--clusters", type=int, default=8); s.add_argument("--overlay", action="store_true", help="composited over a host: the contract's relative coverage threshold, and overlay = true in the sheet"); s.add_argument("--glass", action="store_true", help="glass class: alpha selects what a texel is, so every non-absent texel counts"); s.add_argument("--height", choices=["flat", "luma", "detail"], default="flat"); s.add_argument("--radius", type=int, default=2); s.add_argument("--band", default="2-6"); s.add_argument("--detrend", choices=["columns", "rows"]); s.add_argument("--surface", choices=["colour", "height"], default="colour"); s.add_argument("--clamp", action="store_true"); s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_init)
    s = sub.add_parser("build"); s.add_argument("texture", nargs="?"); s.add_argument("--all", action="store_true"); s.set_defaults(fn=cmd_build)
    s = sub.add_parser("viewer"); s.add_argument("prefix", nargs="?", default=""); s.set_defaults(fn=cmd_viewer)
    s = sub.add_parser("drawings"); s.add_argument("folder"); s.add_argument("--min-corr", type=float, default=0.85); s.add_argument("-v", "--verbose", action="store_true"); s.set_defaults(fn=cmd_drawings)
    s = sub.add_parser("clone"); s.add_argument("master"); s.add_argument("--within", help="folder to search for recolours (default: the master's own folder)"); s.add_argument("--min-corr", type=float, default=0.85); s.add_argument("--dry-run", action="store_true"); s.add_argument("--force", action="store_true"); s.add_argument("--coverage-slack", type=float, default=0.01, help="fraction of texels whose coverage may differ between master and recolour (default 1%%)"); s.add_argument("--margin", type=float, default=0.15, help="a recolour must beat every other master in the folder by this much correlation (default 0.15)"); s.add_argument("--same-finish", action="store_true", help="the cut's finish does not depend on the rock (sand, polished stone): clone without @rock roles"); s.set_defaults(fn=cmd_clone)
    s = sub.add_parser("library"); s.add_argument("filter", nargs="?", default=""); s.set_defaults(fn=cmd_library)
    s = sub.add_parser("selftest", help="check the tool itself: folder spellings, header forms"); s.set_defaults(fn=cmd_selftest)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
