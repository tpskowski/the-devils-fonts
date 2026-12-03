"""Build Mara Voss Distressed from AI-generated outlines. Requires fontTools, Brotli, and Pillow."""
from pathlib import Path
from math import ceil, hypot
from random import Random
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.basePen import BasePen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools import agl

OUT = Path(__file__).resolve().parent
# Contours on a cap-height grid. Coordinates run from cap to baseline.
FORMS = {
"A":"M0 99 Q9 89 17 69 L36 23 Q39 15 29 14 L29 11 Q48 10 62 3 Q58 14 64 29 L84 78 Q88 88 99 80 L100 83 Q91 93 62 102 Q71 92 65 80 L59 63 29 69 24 84 Q22 90 32 90 L31 93Z M34 56 55 52 45 26Z",
"B":"M3 4 Q23 7 42 2 Q77 -2 79 21 Q81 36 62 45 Q89 48 88 71 Q87 102 45 99 L3 100 12 91 12 15Z M33 13 33 43 Q58 41 58 24 Q58 8 33 13Z M33 54 34 87 Q65 96 65 72 Q65 52 33 54Z",
"C":"M82 8 73 32 Q59 6 41 14 Q17 23 24 61 Q31 96 58 87 Q70 83 83 69 L78 91 Q50 112 22 94 Q-2 78 2 46 Q5 17 32 5 Q53 -5 72 5Z",
"D":"M0 4 Q21 6 39 2 Q77 -2 88 33 Q102 79 65 96 Q51 102 30 99 L1 100 12 90 11 15Z M33 13 34 86 Q57 97 67 75 Q77 53 63 28 Q53 11 33 13Z",
"E":"M2 5 74 2 77 25 65 15 34 14 33 43 54 42 63 32 61 63 53 53 33 54 34 87 61 88 82 72 75 99 2 100 12 90 12 16Z",
"F":"M2 5 74 2 77 26 64 15 34 14 33 46 53 45 63 35 61 67 52 56 33 57 34 88 48 98 1 100 12 90 12 15Z",
"G":"M84 8 75 31 Q61 8 43 13 Q20 18 24 57 Q27 91 53 90 L64 86 63 62 49 53 92 51 84 62 85 92 Q56 106 32 98 Q1 89 2 53 Q2 18 34 4 Q54 -4 74 5Z",
"H":"M1 5 41 2 32 12 32 43 65 43 65 13 55 5 96 1 86 13 87 88 98 98 56 100 66 89 65 54 32 55 33 88 44 98 1 100 12 89 11 16Z",
"I":"M3 5 45 1 35 12 35 86 47 98 2 100 13 88 13 16Z",
"J":"M22 5 68 1 57 13 57 66 Q57 97 34 101 Q13 105 1 88 L10 68 Q19 93 29 90 Q37 88 36 68 L35 15Z",
"K":"M2 5 42 2 32 13 32 49 66 13 57 5 93 2 77 15 48 44 80 84 98 98 66 100 32 56 33 88 44 98 1 100 12 90 12 15Z",
"L":"M1 5 46 2 33 13 34 86 58 88 80 71 73 99 1 100 12 89 12 15Z",
"M":"M1 24 Q12 5 30 2 Q36 3 39 13 Q49 6 59 4 Q66 5 70 17 L84 6 Q99 13 113 0 Q117 -1 113 5 Q102 17 102 37 L103 74 Q103 90 113 82 L115 84 Q109 92 79 102 Q85 91 85 77 L85 36 Q85 18 77 22 Q69 25 68 34 L68 74 Q68 81 71 84 L50 97 50 39 Q50 19 42 23 Q33 25 33 38 L33 70 Q33 89 45 83 L46 85 40 96 Q23 87 0 104 Q12 91 14 79 Q17 66 16 32 Q17 14 4 24Z",
"N":"M0 6 26 2 72 68 70 19 Q70 10 58 5 L90 2 Q82 12 82 24 L83 98 72 101 23 33 24 83 36 98 1 100 Q13 89 13 75 L13 20Z",
"O":"M39 4 Q66 -6 84 13 Q107 39 91 70 Q75 101 46 102 Q18 103 6 81 Q-6 57 10 30 Q20 12 39 4Z M32 22 Q16 38 27 64 Q37 88 57 84 Q75 80 76 59 Q75 35 59 24 Q44 12 32 22Z",
"P":"M2 5 Q20 7 41 2 Q77 -3 82 23 Q87 56 50 62 L33 62 34 87 47 98 1 100 12 90 12 16Z M33 14 33 51 Q50 55 59 40 Q70 11 33 14Z",
"Q":"M43 2 Q77 -5 89 28 Q105 75 66 95 Q77 99 98 90 Q86 112 69 110 Q56 108 45 100 Q14 104 5 72 Q-5 43 12 19 Q27 4 43 2Z M37 14 Q18 22 24 54 Q30 88 49 90 Q69 95 72 64 Q73 38 60 20 Q51 9 37 14Z",
"R":"M1 19 Q18 5 34 2 L33 10 Q50 -3 66 4 Q81 10 78 26 Q76 38 58 48 L76 72 Q86 86 96 78 L98 80 Q90 92 76 96 Q64 100 53 80 L36 53 Q59 44 58 25 Q57 11 46 13 Q36 14 34 20 L34 75 Q34 88 44 86 L45 89 Q21 93 1 103 Q12 91 13 76 L13 31 Q13 14 2 21Z",
"S":"M81 9 Q78 16 68 28 L62 28 Q59 17 49 13 Q33 6 30 17 Q27 27 48 37 L62 44 Q88 56 82 75 Q77 94 49 103 Q37 106 14 94 Q8 91 0 98 L0 94 21 69 24 70 Q25 79 45 87 Q61 94 65 83 Q69 73 48 63 L23 50 Q0 39 8 23 Q18 6 40 1 Q56 -3 72 6Z",
"T":"M6 4 88 2 90 29 77 15 57 14 58 87 70 98 23 100 36 87 35 15 16 16 0 30Z",
"U":"M1 5 43 2 33 14 33 63 Q33 90 52 89 Q72 91 72 64 L71 17 59 5 93 2 83 15 84 63 Q85 102 49 102 Q12 103 12 68 L11 16Z",
"V":"M0 25 Q10 11 28 5 Q35 4 42 21 L64 73 77 45 Q90 15 69 17 L68 15 Q79 7 91 0 Q111 9 100 28 L82 58 62 92 47 102 Q37 64 22 35 Q13 14 2 28Z",
"W":"M0 4 40 2 33 11 48 72 61 39 52 14 43 4 80 2 73 11 92 72 109 14 100 4 129 2 119 15 94 98 83 101 65 55 48 98 37 101 12 16Z",
"X":"M0 4 42 2 35 11 54 40 75 12 68 5 96 3 83 17 60 49 86 87 99 98 61 99 68 90 47 59 24 89 31 98 1 99 14 84 41 51 14 15Z",
"Y":"M1 4 41 2 34 11 54 47 74 13 67 5 96 3 83 16 60 57 60 89 71 98 29 99 40 89 40 60 13 16Z",
"Z":"M7 4 81 2 80 11 28 88 62 88 82 72 77 99 2 99 2 91 55 14 23 15 5 28Z",
}
MARKS = {
"0":"M32 2 Q65 -3 67 43 Q72 92 43 100 Q9 111 4 64 Q-2 11 32 2Z M27 15 Q14 31 24 70 Q33 100 44 85 Q56 67 45 29 Q39 6 27 15Z",
"1":"M4 23 36 2 42 4 41 87 54 98 5 100 20 89 21 25Z",
"2":"M3 29 Q11 -2 40 2 Q66 4 64 31 Q62 52 23 82 L54 84 69 71 63 99 2 100 3 88 Q43 47 43 29 Q42 7 25 16 L10 36Z",
"3":"M3 19 Q21 -1 44 3 Q73 9 56 36 L43 47 Q65 47 65 67 Q66 96 38 101 Q15 104 1 91 L9 74 Q24 101 39 87 Q54 66 33 56 L18 55 21 46 Q47 36 42 20 Q37 8 15 24Z",
"4":"M43 2 59 1 58 61 69 60 67 73 57 74 57 89 67 98 28 100 39 88 39 75 1 75 1 65Z M14 62 40 62 42 24Z",
"5":"M10 4 62 2 57 19 21 18 18 39 Q47 29 60 50 Q75 76 53 95 Q30 113 2 91 L8 75 Q27 98 40 86 Q55 72 41 57 Q28 45 7 54Z",
"6":"M58 2 52 15 Q24 18 20 49 Q46 32 61 54 Q77 82 53 96 Q28 111 11 91 Q-2 74 5 45 Q15 8 58 2Z M22 60 Q19 79 34 88 Q50 97 50 74 Q47 49 22 60Z",
"7":"M6 4 70 2 68 14 Q40 61 35 99 L12 101 Q23 62 50 20 L18 19 2 33Z",
"8":"M29 2 Q57 -3 63 18 Q68 33 49 47 Q73 63 64 83 Q56 101 32 102 Q5 103 3 82 Q0 65 22 51 Q-1 37 7 20 Q13 6 29 2Z M28 12 Q12 25 38 41 Q52 28 43 16 Q36 8 28 12Z M31 58 Q13 75 27 88 Q42 100 48 84 Q53 70 31 58Z",
"9":"M15 7 Q46 -7 59 18 Q72 43 57 73 Q44 99 12 102 L17 89 Q41 84 46 55 Q15 67 5 43 Q-4 22 15 7Z M26 14 Q13 22 24 41 Q32 54 47 44 Q48 22 35 15Z",
"+":"M4 47 23 47 23 27 34 26 34 46 54 45 54 56 34 57 34 77 23 78 23 57 4 58Z",
"-":"M2 50 42 47 40 58 1 60Z",
".":"M4 88 15 84 20 94 11 101 2 97Z",
",":"M5 87 18 83 21 95 7 114 3 111 10 99 3 96Z",
"'":"M5 4 16 1 18 12 6 30 2 28 8 15 2 12Z",
":":"M4 36 15 32 19 42 10 48 2 43Z M4 88 15 84 19 94 10 100 2 95Z",
"!":"M4 4 27 1 18 69 10 74Z M7 88 18 84 22 94 13 101 5 97Z",
"?":"M2 21 Q15 -3 39 2 Q65 6 59 29 Q56 41 37 51 Q25 58 25 73 L16 74 Q12 56 30 39 Q48 20 34 14 Q18 9 8 30Z M16 88 27 84 31 94 22 101 14 97Z",
"/":"M0 103 42 0 52 0 11 103Z",
}

class Contours(BasePen):
    def __init__(self):
        super().__init__(None)
        self.paths = []

    def _moveTo(self, p):
        self.path = [p]
        self.paths.append(self.path)

    def _lineTo(self, p):
        self.path.append(p)

    def _qCurveToOne(self, b, c):
        a = self.path[-1]
        count = max(2, ceil((hypot(b[0]-a[0], b[1]-a[1]) + hypot(c[0]-b[0], c[1]-b[1])) / 4))
        for i in range(1, count+1):
            t = i/count
            self.path.append(tuple((1-t)**2*x + 2*t*(1-t)*y + t*t*z for x,y,z in zip(a,b,c)))

    def _closePath(self):
        pass


def build(text_cut=False):
    from impression import BANDS, impression, trace, source, text_wear
    from text_capitals import CAPITALS, refine_title_capital
    from fontTools.colorLib.builder import buildCOLR, buildCPAL
    from fontTools.ttLib.tables.otTables import PaintFormat
    family_name = "Mara Voss Distressed Text" if text_cut else "Mara Voss Distressed"
    output = OUT.with_name("mara-voss-distressed-text") if text_cut else OUT
    version = (output / "VERSION").read_text(encoding="ascii").strip()
    ps_name = family_name.replace(" ", "") + "-Regular"
    small_cap_stretch = 1.16 if text_cut else 1.0
    paints = {}
    fb = FontBuilder(1000,isTTF=True)
    space = TTGlyphPen(None).glyph()
    glyphs, metrics, cmap = {".notdef":space,"space":space},{".notdef":(500,0),"space":(240,0)},{32:"space"}
    forms = {**FORMS,**MARKS,**{k.lower():v for k,v in FORMS.items()}, "a.alt":FORMS["A"], "s.alt":FORMS["S"]}
    capitals = CAPITALS if text_cut else {}
    forms.update({letter: path for letter, (advance, path) in capitals.items()})
    for c,path in forms.items():
        name = agl.UV2AGL.get(ord(c),"uni%04X"%ord(c)) if len(c)==1 else c
        outlines=Contours()
        parse_path(path,outlines)
        # For these drawn letters every ink band follows one Bezier outline.
        # V is sampled from the title; lowercase v uses the drawn V outline.
        reference = c if c in source() else c.lower()
        sampled_edge = c not in capitals and reference in source()
        im,scale=impression(c,outlines.paths,c.islower(),reference if sampled_edge else None)
        # Punctuation keeps its original position on the common baseline.
        top=min(y for ring in outlines.paths for x,y in ring)
        baseline=im.height*scale-15 if c not in MARKS else (103-top)*scale
        # Lowercase is a wide-cut small capital. Allow extra white space beside
        # straight stems; the diagonals already provide some of their own.
        small = c.islower()
        width = 1.045 if small else 1.0
        bearing = (13 if c[0] in "avwty" else 21) if small else 0
        advance=round(im.width*scale*width)+34+2*bearing
        if c in capitals:
            # Fit both the silhouette and its ink chips to the existing advance.
            advance = capitals[c][0]
            width = (advance - 34) / (im.width * scale)

        if sampled_edge:
            from PIL import ImageFilter, ImageChops
            # Separate small ink voids from the silhouette so all six densities
            # meet at a single outline around each arch and hooked terminal.
            closed=im.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
            edge=trace(closed.filter(ImageFilter.GaussianBlur(.85)),142,scale,baseline)
            inside=closed.point(lambda v: 255 if v>=148 else 0)
            inside=inside.filter(ImageFilter.MinFilter(5 if c == "M" else 9))
            wear=ImageChops.multiply(inside,ImageChops.invert(im))
        def add_layer(key, level, damage_image):
            pen=TTGlyphPen(None)
            if sampled_edge:
                edge.draw(pen,None)
            else:
                left=min(x for ring in outlines.paths for x,y in ring)
                transform=(scale,0,0,-scale,19+(3-left)*scale,baseline+(top-3)*scale)
                parse_path(path, TransformPen(pen,transform))
            damage=trace(damage_image,256-level,scale,baseline)
            damage.draw(ReverseContourPen(pen),None)
            g=pen.glyph()
            if small and g.numberOfContours:
                for i,(x,y) in enumerate(g.coordinates):
                    g.coordinates[i] = (round(x*width)+bearing,round(y*small_cap_stretch))
            elif c in capitals:
                for i,(x,y) in enumerate(g.coordinates):
                    g.coordinates[i] = (round(19 + (x-19)*width), y)
            elif text_cut and c in ("M", "V"):
                refine_title_capital(c, g)
            glyphs[key]=g
            metrics[key]=(advance,min(g.coordinates)[0] if g.numberOfContours else 0)
        damage_image = wear if sampled_edge else im
        fallback_level = 204
        fallback_damage = text_wear(damage_image, 256-fallback_level, scale) if text_cut else damage_image
        add_layer(name, fallback_level, fallback_damage)
        if len(c)==1:cmap[ord(c)]=name
        previous=0.
        layers=[]
        for i,(level,density) in enumerate(BANDS):
            key=f"{name}.ink{i}"
            add_layer(key,level,damage_image)
            layers.append({"Format":PaintFormat.PaintGlyph,"Glyph":key,"Paint":{
                "Format":PaintFormat.PaintSolid,"PaletteIndex":65535,"Alpha":(density-previous)/(1-previous)}})
            previous=density
        paints[name]={"Format":PaintFormat.PaintColrLayers,"Layers":layers}
    for code,base in [(0x2019,"'"),(0x2212,"-"),(160," ")]:
        cmap[code] = cmap[ord(base)]
    from accents import add_accents
    composition_feature = add_accents(glyphs,metrics,cmap,paints)
    fb.setupGlyphOrder(list(glyphs));fb.setupCharacterMap(cmap);fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics);fb.setupHorizontalHeader(ascent=900,descent=-155)
    fb.setupNameTable({"familyName":family_name,"styleName":"Regular","uniqueFontIdentifier":f"{ps_name}-{version}",
                       "fullName":family_name+" Regular","psName":ps_name,"version":f"Version {version}",
                       "licenseDescription":"CC0 1.0 Universal",
                       "licenseInfoURL":"https://creativecommons.org/publicdomain/zero/1.0/"})
    fb.setupOS2(sTypoAscender=900,sTypoDescender=-155,usWinAscent=1030,usWinDescent=155,sCapHeight=720,sxHeight=glyphs["x"].yMax if text_cut else 530)
    fb.font["head"].fontRevision = float(version)
    fb.font["COLR"]=buildCOLR(paints,version=1,glyphMap=fb.font.getReverseGlyphMap())
    fb.font["CPAL"]=buildCPAL([[(0.,0.,0.,1.)]])
    fb.setupPost()
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    # Keep the conspicuous diagonal pairs from opening up at headline sizes.
    pairs = {"AV":-54,"VA":-52,"WA":-44,"TA":-52,"AT":-38,"AY":-46,"Vo":-43,"To":-48,"Ma":-8,"ra":-4,"vo":-12}
    addOpenTypeFeaturesFromString(fb.font,composition_feature+" feature kern { "+" ".join(f"pos {k[0]} {k[1]} {v};" for k,v in pairs.items())+" } kern; feature calt { sub a r a' by a.alt; sub s s' by s.alt; } calt;")
    fb.save(output / (ps_name+".ttf"))
    fb.font.flavor = "woff2"
    fb.save(output / (ps_name+".woff2"))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", action="store_true", help="build the small-size text cut")
    build(text_cut=parser.parse_args().text)
