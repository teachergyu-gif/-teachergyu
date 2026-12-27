"""CFF(OTF) → TrueType(TTF) 변환 (MuPDF가 CID CFF 글꼴을 잘못 그려서)"""
import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def conv(inp, outp, max_err=1.0):
    f = TTFont(inp)
    gs = f.getGlyphSet(); order = f.getGlyphOrder()
    glyf = newTable('glyf'); glyf.glyphOrder = order; glyf.glyphs = {}
    for name in order:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, max_err, reverse_direction=True))
        glyf.glyphs[name] = pen.glyph()
    f['loca'] = newTable('loca'); f['glyf'] = glyf
    del f['CFF ']
    if 'VORG' in f: del f['VORG']
    f['maxp'] = newTable('maxp'); m = f['maxp']; m.tableVersion = 0x00010000
    for k in ('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements','maxPoints','maxContours','maxCompositePoints','maxCompositeContours','maxComponentDepth'): setattr(m, k, 0)
    m.maxZones = 1; m.numGlyphs = len(order)
    f['head'].indexToLocFormat = 0; f['head'].glyphDataFormat = 0
    f['post'].formatType = 2.0; f['post'].extraNames = []; f['post'].mapping = {}
    f.sfntVersion = '\x00\x01\x00\x00'
    f.save(outp)
if __name__ == '__main__': conv(sys.argv[1], sys.argv[2])
