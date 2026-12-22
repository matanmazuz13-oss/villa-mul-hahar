# letter outlines + positions of "מול ההר" in Frank Ruhl Libre (weight 500, letter-spacing .04em, as in the CSS)
import json, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
f=TTFont('../fonts/frank-ruhl-hebrew.woff2'); f.flavor=None
f=instancer.instantiateVariableFont(f,{"wght":500}); f.save('frank500.ttf')
data=open('frank500.ttf','rb').read()
face=hb.Face(data); font=hb.Font(face); buf=hb.Buffer(); buf.add_str("מול ההר"); buf.guess_segment_properties(); hb.shape(font,buf,{"kern":True})
gs=f.getGlyphSet(); order=f.getGlyphOrder(); upem=f['head'].unitsPerEm; hh=f['hhea']
LS=round(.04*upem)
x=0; out=[]
for info,pos in zip(buf.glyph_infos,buf.glyph_positions):   # visual order, left to right
    name=order[info.codepoint]; pen=SVGPathPen(gs); tp=TransformPen(pen,(1,0,0,-1,x+pos.x_offset,-pos.y_offset)); gs[name].draw(tp)
    out.append(dict(name=name,x=x,adv=pos.x_advance,d=pen.getCommands(),cl=info.cluster)); x+=pos.x_advance+LS
x-=LS
print('upem',upem,'asc',hh.ascent,'desc',hh.descent,'width',x)
json.dump(dict(upem=upem,asc=hh.ascent,desc=hh.descent,width=x,glyphs=out),open('glyphs.json','w'))
for g in out: print(g['name'],g['x'],g['adv'],len(g['d']))
