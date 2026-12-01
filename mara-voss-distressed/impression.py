"""Vectorize sampled ink density. No paper pixels are embedded in the font."""
from functools import lru_cache
from math import hypot
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from fontTools.pens.ttGlyphPen import TTGlyphPen

# Density thresholds and the cumulative opacity represented by each band.
BANDS = [(30,.25),(95,.53),(158,.74),(200,.85),(225,.94),(247,1.)]


@lru_cache
def source():
    ref = Image.open(Path(__file__).with_name("impression-reference.png")).convert("L")
    density = ref.point(lambda v: round(max(0,min(1,(236-v)/209))*255))
    dark = {(x,y) for y in range(ref.height) for x in range(ref.width) if ref.getpixel((x,y))<160}
    letters = []
    while dark:
        points = [dark.pop()]
        for x,y in points:
            for n in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if n in dark:
                    dark.remove(n)
                    points.append(n)
        if len(points)<1000:
            continue
        mask = Image.new("L",ref.size)
        ImageDraw.Draw(mask).point(points,fill=255)
        mask = mask.filter(ImageFilter.MaxFilter(5))
        letter = ImageChops.multiply(mask,density)
        box = mask.getbbox()
        letters.append((box[0],letter.crop(box),mask.crop(box)))
    letters.sort(key=lambda item:item[0])
    assert len(letters)==8
    return dict(zip(("M","a","r","a.alt","V","o","s","s.alt"),letters))


@lru_cache
def ink_patches():
    patches=[]
    for _,image,mask in source().values():
        # Contiguous pieces retain the relationships between pinholes, worn
        # fibres and the surrounding softer ink. Exclude outlines and counters.
        interior = mask.filter(ImageFilter.MinFilter(5))
        for y in range(2,image.height-12,3):
            for x in range(2,image.width-12,3):
                box=(x,y,x+12,y+12)
                if interior.crop(box).getextrema()[0]==255:
                    patches.append(image.crop(box))
    return patches


def sharpen_ink_edge(image):
    # Reconstruct the edge between samples before vectorization. The gray
    # ramp in the reference already includes antialiasing at its original size.
    # Carrying that ramp into every opacity layer makes an enlarged edge bloom.
    ink = image.resize((image.width*2,image.height*2), Image.Resampling.BICUBIC)
    silhouette = ink.point(lambda v: 255 if v >= 120 else 0)
    silhouette = silhouette.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    inner = silhouette.filter(ImageFilter.MinFilter(7))
    crisp = ink.point(lambda v: max(0,min(255,round((v-120)*4.6+128))))
    return Image.composite(ink,crisp,inner)


def impression(name,paths,small):
    key=name if name in source() else name.lower()
    if key in source():
        im=source()[key][1]
        # Preserve the actual relative proportions and the oversize initial M.
        height = {"M":850,"V":662}.get(name,530 if small else 730)
        if key in ("V","o","r","s","s.alt"):
            im=sharpen_ink_edge(im)
        return im,height/im.height
    coords=[xy for ring in paths for xy in ring]
    left=min(x for x,y in coords);top=min(y for x,y in coords)
    w=round(max(x for x,y in coords)-left)+7
    h=round(max(y for x,y in coords)-top)+7
    mask=Image.new("L",(w*3,h*3))
    for ring in paths:
        ringmask=Image.new("L",mask.size)
        ImageDraw.Draw(ringmask).polygon([((x-left+3)*3,(y-top+3)*3) for x,y in ring],fill=255)
        mask=ImageChops.difference(mask,ringmask)
    mask=mask.resize((w,h),Image.Resampling.LANCZOS)
    rng=Random(name)
    patches=ink_patches()
    grain=Image.new("L",mask.size,245)
    feather=Image.new("L",(12,12))
    feather.putdata([min(255,85*(1+min(x,y))) for y in range(12) for x in range(12)])
    for y in range(-3,h,9):
        for x in range(-3,w,9):
            grain.paste(rng.choice(patches),(x,y),feather)
    scale=5.25 if small else 7.2
    # The drawn outline supplies the boundary. Trace only lost ink far
    # enough inside that a missing fibre cannot split a pointed terminal.
    rim = 5 if name.lower() in ("l","m","v","w","x","y","z","0","2","7","8","9","-") else 3
    interior=mask.filter(ImageFilter.MinFilter(rim)).point(lambda v: 255 if v>240 else 0)
    return ImageChops.multiply(interior, ImageChops.invert(grain)),scale


def text_wear(image, threshold, scale):
    """Keep up to three substantial interior chips in the monochrome text cut."""
    pixels = image.load()
    pending = {(x, y) for y in range(image.height) for x in range(image.width)
               if pixels[x, y] >= threshold}
    chips = []
    while pending:
        chip = [pending.pop()]
        for x, y in chip:
            for neighbor in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if neighbor in pending:
                    pending.remove(neighbor)
                    chip.append(neighbor)
        # Measure in font units squared because sampled and drawn glyphs
        # have different source resolutions.
        if len(chip) * scale**2 >= 200:
            chips.append(chip)

    # Preserve the gray ramp around each retained chip for trace().
    result = image.point(lambda v: v if v < threshold else 0)
    kept = result.load()
    for chip in sorted(chips, key=lambda c: (-len(c), min(c)))[:3]:
        for x, y in chip:
            kept[x, y] = pixels[x, y]
    return result


def simplify(points):
    if len(points)<=2:
        return points
    (a,b),(c,d)=points[0],points[-1]
    length=hypot(c-a,d-b)
    distances=[abs((c-a)*(b-y)-(a-x)*(d-b))/length if length else hypot(x-a,y-b) for x,y in points]
    i=max(range(len(points)),key=distances.__getitem__)
    if distances[i]<=.22:
        return [points[0],points[-1]]
    return simplify(points[:i+1])[:-1]+simplify(points[i:])


def trace(image, threshold, scale, baseline):
    """March interpolated iso-density contours; preserve clear counters."""
    im=Image.new("L",(image.width+2,image.height+2))
    im.paste(image,(1,1))
    pix=im.load()
    edges={}
    for y in range(im.height-1):
        for x in range(im.width-1):
            pts=((x,y),(x+1,y),(x+1,y+1),(x,y+1))
            vs=[pix[p] for p in pts]
            if min(vs)>=threshold or max(vs)<threshold:continue
            for ids in ((0,1,2),(0,2,3)):
                cross=[]
                for i,j in zip(ids,ids[1:]+ids[:1]):
                    if (vs[i]>=threshold)==(vs[j]>=threshold):continue
                    # Half-integer isovalue avoids coincident vertex cases.
                    t=(threshold-.5-vs[i])/(vs[j]-vs[i])
                    cross.append(tuple(round(a+t*(b-a),5) for a,b in zip(pts[i],pts[j])))
                if cross:
                    a,b=cross
                    c=pts[next(i for i in ids if vs[i]>=threshold)]
                    if (b[0]-a[0])*(c[1]-a[1]) < (b[1]-a[1])*(c[0]-a[0]):a,b=b,a
                    edges[a]=b
    pen=TTGlyphPen(None)
    while edges:
        first=next(iter(edges));ring=[first];p=edges.pop(first)
        while p!=first:
            ring.append(p);p=edges.pop(p)
        if len(ring)<3:continue
        mid=len(ring)//2
        ring=simplify(ring[:mid+1])[:-1]+simplify(ring[mid:]+[first])[:-1]
        vertices=[(round(19+(x-1)*scale),round(baseline-(y-1)*scale)) for x,y in ring]
        if len(set(vertices))<3:continue
        pen.moveTo(vertices[0])
        for pt in vertices[1:]:pen.lineTo(pt)
        pen.closePath()
    return pen.glyph()
