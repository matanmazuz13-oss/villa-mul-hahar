# stroke order + center lines for "מול ההר" in Frank Ruhl Libre (font units, y down = svg).
import json, heapq, numpy as np
from PIL import Image
from skimage.morphology import medial_axis
S=.5; X0=-100; Y0=-1100
fill=np.array(Image.open('fill.png').convert('L'))>128
sk,dist=medial_axis(fill,return_distance=True)
ys,xs=np.nonzero(sk); pts=set(zip(ys.tolist(),xs.tolist()))
print('max half-thickness (units):',round(dist[sk].max()/S), ' p95:',round(np.percentile(dist[sk],95)/S))
def px(u,v): return (round((v-Y0)*S), round((u-X0)*S))
def un(p): return ((p[1])/S+X0, (p[0])/S+Y0)
def snap(u,v,r=18):
    y,x=px(u,v); best=None
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            q=(y+dy,x+dx)
            if q in pts:
                d=dy*dy+dx*dx
                if best is None or d<best[0]: best=(d,q)
    return best[1] if best else None
def route(a,b):
    # shortest path on the skeleton (8-connected)
    D={a:0}; prev={}; h=[(0,a)]
    while h:
        d,p=heapq.heappop(h)
        if p==b: break
        if d>D[p]: continue
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                q=(p[0]+dy,p[1]+dx)
                if q!=p and q in pts:
                    nd=d+(1.414 if dy and dx else 1)
                    if nd<D.get(q,1e9): D[q]=nd; prev[q]=p; heapq.heappush(h,(nd,q))
    if b not in D: return None,1e9
    path=[b]
    while path[-1]!=a: path.append(prev[path[-1]])
    return path[::-1],D[b]
W=json.load(open('waypoints.json'))
out=[]
for st in W:
    poly=[]
    wp=st['p']
    for i in range(len(wp)-1):
        (u1,v1),(u2,v2)=wp[i],wp[i+1]
        a,b=snap(u1,v1),snap(u2,v2); seg=None
        if a and b:
            path,L=route(a,b); straight=np.hypot(u2-u1,v2-v1)*S
            if path and L<1.5*straight+6: seg=[un(p) for p in path]
        if seg is None: seg=[(u1,v1),(u2,v2)]
        if poly: seg=seg[1:]
        poly+=seg
    # replace snapped ends by the given end points (they reach into the terminals)
    poly[0]=tuple(wp[0]); poly[-1]=tuple(wp[-1])
    out.append(dict(name=st['name'],pts=poly,dot=st.get('dot',False)))
json.dump(out,open('strokes.json','w'))
print([ (s['name'],len(s['pts'])) for s in out])
