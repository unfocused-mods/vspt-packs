"""Tests for vsmat's emitter rules, ported from vs-rtx's copy: the per-entry colour temperature (the `k` legend token)
and an art-coloured emitter's emissive_nits as the luminance it emits on average (vs-rtx decision 0024).
Run from the workspace: python tools/vsmat/test_vsmat.py"""
import importlib.util
import json
import pathlib
import re
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vsmat", HERE / "vsmat.py")
vsmat = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]
spec.loader.exec_module(vsmat)
WORKSPACE = HERE.parents[1]                        # conquest/: vsmat.json, materials/src, pack/
MAPS = WORKSPACE / "pack" / "textures" / "game"    # the kit's layout: <tex>.tracedalbedo.png, _m.png, .material.json


def srgb_to_lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def header(tex):
    """A sheet's header values, as vsmat reads them (comments after a value dropped)."""
    out = {}
    for line in (WORKSPACE / "materials" / "src" / "game" / (tex + ".mat")).read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            break
        m = re.match(r"(\w+)\s*=\s*([^#]*)", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def built(tex):
    """(base colour, _m map, pack scalars) of a built texture, or None when it is not built."""
    from PIL import Image
    base = MAPS / (tex + ".tracedalbedo.png")
    mask = MAPS / (tex + "_m.png")
    rules = MAPS / (tex + ".material.json")
    if not (base.exists() and mask.exists() and rules.exists()):
        return None
    return Image.open(base).convert("RGBA"), Image.open(mask).convert("RGBA"), json.loads(rules.read_text(encoding="utf-8"))


class BlackbodyTests(unittest.TestCase):
    def test_matches_the_packs_blackbody(self):
        # src/VsRtx.Capture/Blackbody.ToRec2020 at 2,800 K is (1.446, 0.889, 0.298) in Rec.2020; to Rec.709, brightest 1.
        r2020 = (1.446, 0.889, 0.298)
        m = ((1.6605, -0.5876, -0.0728), (-0.1246, 1.1329, -0.0083), (-0.0182, -0.1006, 1.1187))
        r709 = [max(0.0, sum(m[i][j] * r2020[j] for j in range(3))) for i in range(3)]
        top = max(r709)
        expected = [c / top for c in r709]
        for got, want in zip(vsmat.blackbody_rec709(2800), expected):
            self.assertAlmostEqual(got, want, delta=0.01)

    def test_white_near_6500_and_no_blue_at_1900(self):
        self.assertTrue(all(c > 0.9 for c in vsmat.blackbody_rec709(6500)))
        self.assertLess(vsmat.blackbody_rec709(1900)[2], 0.01)

    def test_warmer_is_redder(self):
        greens = [vsmat.blackbody_rec709(k)[1] for k in (1900, 2800, 4000, 5500)]
        self.assertEqual(greens, sorted(greens))


class ArtLuminanceTests(unittest.TestCase):
    """Art-coloured emitters: the sheet's emissive_nits is the luminance they emit on average (vs-rtx decision 0024)."""

    def test_pack_nits_are_the_sheets_over_the_art_luminance(self):
        head = {"emissive_nits": "21300", "emissive_flicker": "0.15 8"}
        self.assertEqual(vsmat.sheet_scalars(head)["emissiveNits"], 21300.0)
        self.assertAlmostEqual(vsmat.sheet_scalars(head, 0.085)["emissiveNits"], 21300 / 0.085, delta=0.1)

    def test_built_torch_emits_its_sheets_nits_on_average(self):
        # Conquest's placed torch draws its flame from the torch holder's texture (shapes/block/wood/torch/basic-lit-*).
        tex = "block/metal/torchholder/aged"
        maps = built(tex)
        if maps is None:
            self.skipTest("the torch holder sheet is not built")
        base, mask, rules = maps
        weight = emitted = 0.0
        for (r, g, b, _), (_, _, m, _) in zip(base.getdata(), mask.getdata()):
            if m == 0:
                continue
            w = (m / 255) ** 2
            y = 0.2126 * min(srgb_to_lin(r), 0.9) + 0.7152 * min(srgb_to_lin(g), 0.9) + 0.0722 * min(srgb_to_lin(b), 0.9)
            weight += w
            emitted += w * y * rules["emissiveNits"]
        want = float(header(tex)["emissive_nits"])
        self.assertAlmostEqual(emitted / weight, want, delta=want * 0.02)


class LampSheetTests(unittest.TestCase):
    """Conquest's lamps read as vanilla's (vspt-issues#14): each flame texel its shapes sample emits the k entry's
    e^2 x emissive_nits, in its blackbody's hue."""

    def check(self, tex, texels, e, kelvin):
        maps = built(tex)
        if maps is None:
            self.skipTest(f"{tex} is not built")
        base, mask, rules = maps
        nits = rules["emissiveNits"]
        self.assertNotIn("emissiveKelvin", rules)   # a k entry's colour is its base colour; a header kelvin overrides it
        want = vsmat.blackbody_rec709(kelvin)
        for texel in texels:
            r, g, b, _ = base.getpixel(texel)
            luminance = 0.2126 * srgb_to_lin(r) + 0.7152 * srgb_to_lin(g) + 0.0722 * srgb_to_lin(b)
            emitted = luminance * (mask.getpixel(texel)[2] / 255) ** 2 * nits
            self.assertAlmostEqual(emitted / (e * e * nits), 1.0, delta=0.08, msg=f"{tex} texel {texel}")
            got = [srgb_to_lin(c) for c in (r, g, b)]
            self.assertAlmostEqual(got[1] / got[0], want[1] / want[0], delta=0.02, msg=f"{tex} texel {texel} hue")

    def test_lantern_flame_is_vanillas_lantern_flame(self):
        # The flame box's texels (large and small lantern shapes): vanilla's lantern flame, 359,000 nits on a box enlarged
        # to 0.0216 m2, 24,400 lm; the renderer enlarges this one the same way, so the same values.
        self.check("block/metal/lantern/copper_1", [(14, 21), (13, 21), (14, 20), (13, 22), (14, 22)], 0.73, 3400)
        nits = built("block/metal/lantern/copper_1")[2]["emissiveNits"] * 0.73 ** 2
        # The renderer enlarges a lantern's flame 2.4 times wherever it is drawn (vs-rtx decision 0023, round 6); 1.3 times
        # vanilla's light, for the lattice Conquest hangs in front of the panes (2026-10-13).
        self.assertAlmostEqual(3.14159265 * nits * 0.00375 * 2.4 * 2.4, 24400 * 1.3, delta=24400 * 1.3 * 0.02)

    def test_candle_and_chandelier_flames_are_vanillas_candle_flame(self):
        self.check("block/candle", [(11, 9), (12, 9), (11, 10), (12, 10)], 0.5, 1900)
        self.check("block/metal/chandelier/chandelier", [(15, 20), (16, 20), (15, 21), (16, 21)], 0.5, 1900)

    def test_bowl_lamp_flame_is_vanillas_oil_lamp_flame(self):
        # vs-rtx decision 0033, round 2: vanilla's oil lamp flame is block/fire's lamp texels, 110,000 nits in the amber
        # c0.9,0.514,0.047, on Flame3's five faces (1.75 square sixteenths): about 2,360 lm. The bowl lamp's flame is a
        # 0.4 sixteenths cube, six faces each on one of these texels, so the same light at 6 x 0.16 square sixteenths.
        for tex in ("block/clay/bowl/brown", "block/clay/bowl/black", "block/clay/fire-raw"):
            maps = built(tex)
            if maps is None:
                self.skipTest(f"{tex} is not built")
            base, mask, rules = maps
            nits = rules["emissiveNits"]
            self.assertNotIn("emissiveKelvin", rules)
            faces = [(5, 10), (6, 10), (5, 11), (6, 11), (5, 11), (5, 11)]   # north, east, south, west, up, down
            emitted = 0.0
            for texel in faces:
                r, g, b, _ = base.getpixel(texel)
                got = [srgb_to_lin(c) for c in (r, g, b)]
                self.assertAlmostEqual(got[1] / got[0], 0.514 / 0.9, delta=0.02, msg=f"{tex} texel {texel} hue")
                self.assertAlmostEqual(got[2] / got[0], 0.047 / 0.9, delta=0.02, msg=f"{tex} texel {texel} hue")
                luminance = 0.2126 * got[0] + 0.7152 * got[1] + 0.0722 * got[2]
                emitted += luminance * (mask.getpixel(texel)[2] / 255) ** 2 * nits
            vanilla = 3.14159265 * (1.75 / 256) * 0.3317 ** 2 * 1_000_000
            self.assertAlmostEqual(3.14159265 * (0.16 / 256) * emitted, vanilla, delta=vanilla * 0.02, msg=tex)


if __name__ == "__main__":
    unittest.main()
