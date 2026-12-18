import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def otf_to_ttf(src, dst, max_err=1.0):
    font = TTFont(src)
    glyphOrder = font.getGlyphOrder()
    font["loca"] = newTable("loca")
    font["glyf"] = glyf = newTable("glyf")
    glyf.glyphOrder = glyphOrder; glyf.glyphs = {}
    gs = font.getGlyphSet()
    for name in glyphOrder:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, max_err, reverse_direction=True))
        glyf[name] = pen.glyph()
    font["maxp"] = maxp = newTable("maxp"); maxp.tableVersion = 0x00010000
    maxp.maxZones=1; maxp.maxTwilightPoints=0; maxp.maxStorage=0; maxp.maxFunctionDefs=0
    maxp.maxInstructionDefs=0; maxp.maxStackElements=0; maxp.maxSizeOfInstructions=0; maxp.maxComponentElements=0
    maxp.maxPoints=0; maxp.maxContours=0; maxp.maxCompositePoints=0; maxp.maxCompositeContours=0; maxp.maxComponentDepth=0
    font["head"].indexToLocFormat = 0; font["head"].glyphDataFormat = 0
    font["post"].formatType = 2.0; font["post"].extraNames = []; font["post"].mapping = {}
    del font["CFF "]
    if "VORG" in font: del font["VORG"]
    font.sfntVersion = "\x00\x01\x00\x00"
    font.save(dst)
for s in sys.argv[1:]:
    import os
    otf_to_ttf(s, os.path.basename(s).replace('.otf','.ttf'))
