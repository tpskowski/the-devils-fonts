"""Accent shapes in font units, with Unicode precomposition for Latin names."""
import unicodedata

from fontTools import agl
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib.tables.otTables import PaintFormat

# Drawn with the same wedge ends as the display letters. y=0 faces the letter
# for marks above; cedilla hangs below the baseline.
MARKS = {
    0x0300: ("gravecomb", "M8 79 L55 94 122 12 102 0Z"),
    0x0301: ("acutecomb", "M6 10 L74 96 119 88 25 0Z"),
    0x0302: ("circumflexcomb", "M0 7 L67 91 102 94 169 8 144 0 82 53 22 1Z"),
    0x0303: ("tildecomb", "M0 10 Q29 82 87 52 Q141 19 166 66 L180 55 Q154 -14 95 14 Q47 41 16 0Z"),
    0x0304: ("macroncomb", "M0 2 L9 35 168 37 160 3Z"),
    0x0308: ("dieresiscomb", "M0 38 L21 66 52 53 47 19 16 9Z M97 40 L119 67 150 54 145 21 112 10Z"),
    0x030A: ("ringcomb", "M50 1 Q0 2 0 47 Q0 92 50 97 Q103 95 102 50 Q100 1 50 1Z M50 22 Q78 23 79 51 Q79 75 53 76 Q27 74 25 49 Q25 23 50 22Z"),
    0x030C: ("caroncomb", "M0 80 L20 87 82 36 145 89 167 83 101 1 66 0Z"),
    0x0327: ("cedillacomb", "M56 5 L93 5 68 -34 Q105 -33 106 -58 Q103 -101 20 -111 L13 -95 Q72 -78 71 -60 Q68 -45 32 -53Z"),
}

def compound(glyphs, base, mark, x, y):
    pen = TTGlyphPen(glyphs)
    pen.addComponent(base, (1,0,0,1,0,0))
    pen.addComponent(mark, (1,0,0,1,x,y))
    return pen.glyph()

def add_accents(glyphs, metrics, cmap, paints):
    substitutions = []
    for code, (name, path) in MARKS.items():
        pen = TTGlyphPen(None)
        parse_path(path, pen)
        glyphs[name] = pen.glyph()
        glyphs[name].recalcBounds(glyphs)
        metrics[name] = (0, glyphs[name].xMin)
        cmap[code] = name

    for code in range(0xC0, 0x250):
        pieces = unicodedata.normalize("NFD", chr(code))
        if len(pieces) != 2 or not pieces[0].isascii() or ord(pieces[1]) not in MARKS:
            continue
        base = pieces[0]
        if base not in paints:
            continue
        mark = MARKS[ord(pieces[1])][0]
        name = agl.UV2AGL.get(code, f"uni{code:04X}")
        b,m = glyphs[base],glyphs[mark]
        b.recalcBounds(glyphs)
        x = round((b.xMin+b.xMax-m.xMin-m.xMax)/2)
        y = b.yMin+3 if ord(pieces[1]) == 0x0327 else b.yMax+24
        if base.lower() == "c" and ord(pieces[1]) == 0x0327:
            x += 12
        glyphs[name] = compound(glyphs, base, mark, x, y)
        metrics[name] = (metrics[base][0], min(b.xMin, x+m.xMin))
        cmap[code] = name
        # Reuse the textured letter at full fidelity; accents are solid pen marks.
        paints[name] = {"Format":PaintFormat.PaintColrLayers,"Layers":[
            {"Format":PaintFormat.PaintColrGlyph,"Glyph":base},
            {"Format":PaintFormat.PaintTranslate,"dx":x,"dy":y,"Paint":{
                "Format":PaintFormat.PaintGlyph,"Glyph":mark,"Paint":{
                    "Format":PaintFormat.PaintSolid,"PaletteIndex":65535,"Alpha":1.0}}}]}
        substitutions.append(f"sub {base} {mark} by {name};")
    return "feature ccmp { " + " ".join(substitutions) + " } ccmp;"
