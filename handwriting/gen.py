import json, re, numpy as np
G=json.load(open('glyphs.json')); ST=json.load(open('strokes.json'))
def rdp(P,eps):
    P=np.asarray(P,float)
    if len(P)<3: return P.tolist()
    a,b=P[0],P[-1]; ab=b-a; n=np.hypot(*ab)
    d=np.abs(ab[0]*(P[:,1]-a[1])-ab[1]*(P[:,0]-a[0]))/n if n else np.hypot(*(P-a).T)
    i=int(np.argmax(d))
    if d[i]>eps: return rdp(P[:i+1],eps)[:-1]+rdp(P[i:],eps)
    return [P[0].tolist(),P[-1].tolist()]
def smooth(P,k=4):
    P=np.asarray(P,float)
    if len(P)<2*k+1: return P
    Q=P.copy()
    for i in range(1,len(P)-1):
        lo,hi=max(0,i-k),min(len(P),i+k+1); Q[i]=P[lo:hi].mean(0)
    return Q
def num(x): return str(int(round(x)))
def curve(P):
    # Catmull-Rom through the simplified points -> cubic Béziers
    P=[np.array(p) for p in P]
    if len(P)==2: return f"M{num(P[0][0])} {num(P[0][1])}L{num(P[1][0])} {num(P[1][1])}"
    d=f"M{num(P[0][0])} {num(P[0][1])}"
    for i in range(len(P)-1):
        p0=P[i-1] if i>0 else P[i]; p1=P[i]; p2=P[i+1]; p3=P[i+2] if i+2<len(P) else P[i+1]
        c1=p1+(p2-p0)/6; c2=p2-(p3-p1)/6
        d+=f"C{num(c1[0])} {num(c1[1])} {num(c2[0])} {num(c2[1])} {num(p2[0])} {num(p2[1])}"
    return d
paths=[]
for s in ST:
    P=s['pts'] if s['dot'] else rdp(smooth(s['pts']),5)
    paths.append((s['name'],curve(P)))
glyph=' '.join(g['d'] for g in G['glyphs'])
glyph=re.sub(r'-?\d+\.\d+',lambda m:num(float(m.group())),glyph)
VB=(-150,-900,G["width"]+300,1100)
svg=f'''<svg class="hw" viewBox="{' '.join(map(str,VB))}" aria-hidden="true" focusable="false"><defs><linearGradient id="hwGold" gradientUnits="userSpaceOnUse" x1="0" y1="-650" x2="{G['width']}" y2="-50"><stop offset="0" stop-color="#e3c27e"/><stop offset=".28" stop-color="#fff3d2"/><stop offset=".48" stop-color="#eccf8f"/><stop offset=".6" stop-color="#fffaf0"/><stop offset=".8" stop-color="#d8b16a"/><stop offset="1" stop-color="#f6e3b4"/></linearGradient><radialGradient id="hwNib"><stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#fff0c4" stop-opacity=".9"/><stop offset="1" stop-color="#e0ab45" stop-opacity="0"/></radialGradient><mask id="hwMask" maskUnits="userSpaceOnUse" x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"><g fill="none" stroke="#fff" stroke-width="200" stroke-linecap="round" stroke-linejoin="round">{''.join(f'<path d="{d}"/>' for n,d in paths)}</g></mask></defs><path class="ink" fill="url(#hwGold)" d="{glyph}"/><circle class="nib" r="90" fill="url(#hwNib)" opacity="0"/></svg>'''
open('hw-svg.html','w').write(svg); print(len(svg), [n for n,_ in paths])
