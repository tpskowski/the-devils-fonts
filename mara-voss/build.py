"""Build the clean Mara Voss face from the family's quadratic outlines."""
from importlib import import_module
from pathlib import Path
import sys

from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

OUT = Path(__file__).resolve().parent
VERSION = (OUT / "VERSION").read_text(encoding="ascii").strip()
sys.path.insert(0, str(OUT.parent))
family = import_module("mara-voss-distressed.build")
add_accents = import_module("mara-voss-distressed.accents").add_accents


def clean_glyph(path, scale, bearing):
    pen = TTGlyphPen(None)
    parse_path(path, TransformPen(pen, (scale, 0, 0, -scale, 0, 100 * scale)))
    glyph = pen.glyph()
    glyph.recalcBounds({})
    offset = bearing - glyph.xMin
    glyph.coordinates.translate((offset, 0))
    glyph.recalcBounds({})
    return glyph


def build():
    blank = TTGlyphPen(None).glyph()
    glyphs = {".notdef": blank, "space": blank}
    metrics = {".notdef": (500, 0), "space": (300, 0)}
    cmap = {32: "space", 160: "space"}
    paths = {**family.FORMS, **family.MARKS}
    paths.update({letter.lower(): path for letter, path in family.FORMS.items()})
    for char, path in paths.items():
        name = agl.UV2AGL[ord(char)]
        # A higher small-cap line and generous bearings keep short labels open.
        bearing = 33 if char.islower() else 29
        glyph = clean_glyph(path, 6.0 if char.islower() else 7.2, bearing)
        glyphs[name] = glyph
        metrics[name] = (glyph.xMax + bearing, bearing)
        cmap[ord(char)] = name

    cmap[0x2019] = cmap[ord("'")]
    cmap[0x2212] = cmap[ord("-")]
    composition = add_accents(glyphs, metrics, cmap, dict.fromkeys(paths))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-180)
    fb.setupNameTable({
        "familyName": "Mara Voss", "styleName": "Regular",
        "fullName": "Mara Voss Regular", "psName": "MaraVoss-Regular",
        "uniqueFontIdentifier": f"MaraVoss-Regular-{VERSION}", "version": f"Version {VERSION}",
        "licenseDescription": "CC0 1.0 Universal",
        "licenseInfoURL": "https://creativecommons.org/publicdomain/zero/1.0/",
    })
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-180, usWinAscent=950,
                usWinDescent=180, sCapHeight=720, sxHeight=600)
    fb.font["head"].fontRevision = float(VERSION)
    fb.setupPost()
    kern = "feature kern { pos A V -26; pos V A -24; pos T o -20; pos V o -18; } kern;"
    addOpenTypeFeaturesFromString(fb.font, composition + kern)
    fb.save(OUT / "MaraVoss-Regular.ttf")
    fb.font.flavor = "woff2"
    fb.save(OUT / "MaraVoss-Regular.woff2")


if __name__ == "__main__":
    build()
