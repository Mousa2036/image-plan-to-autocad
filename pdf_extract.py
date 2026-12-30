"""Vector-PDF -> DXF tools (from the 11-page villa project).  Run with python3 -I.
  inventory:  python3 -I pdf_extract.py inv plan.pdf [page]            colour/stroke inventory per page
  convert:    python3 -I pdf_extract.py conv plan.pdf page out.dxf K X0 Y0 [colormap.json]
K = metres per PDF point (calibrate: known real length / measured pt length), (X0,Y0) = PDF point that becomes (0,0);
y is flipped (PDF y down -> CAD y up). colormap.json: {"0.15,0.46,0.73":"A-DOOR", ...}; unmapped colours -> layer C_<rgb>.
Always calibrate from a dimension you can read on the sheet and report the residual error."""
import sys, json, math
from collections import defaultdict
import pymupdf as fitz, ezdxf

def col(x):
    c = x.get('color') or x.get('fill'); return tuple(round(v,2) for v in c) if c else None

def inventory(pdf, pages=None):
    d = fitz.open(pdf)
    for pn in (pages if pages is not None else range(len(d))):
        inv = defaultdict(lambda:[0,0.0]); w,h = d[pn].rect.width, d[pn].rect.height
        for x in d[pn].get_drawings():
            c = col(x); inv[c][0]+=1; r=x['rect']; inv[c][1]+=max(r.width,r.height)
        print(f'page {pn+1}: {w:.0f}x{h:.0f} pt, words={len(d[pn].get_text("words"))}')
        for c,(n,l) in sorted(inv.items(), key=lambda t:-t[1][0]): print('   ',c,n,'paths',round(l),'pt')

def bez_arc(p0,p1,p2,p3, rmax=6):
    """fit a circle through start/mid/end of a cubic -> (cx,cy,r,start_deg,end_deg) or None (door swings, arcs)"""
    def b(t):
        m=1-t; return tuple(m**3*p0[i]+3*m*m*t*p1[i]+3*m*t*t*p2[i]+t**3*p3[i] for i in (0,1))
    a=p0; m=b(.5); c=p3
    d=2*(a[0]*(m[1]-c[1])+m[0]*(c[1]-a[1])+c[0]*(a[1]-m[1]))
    if abs(d)<1e-9: return None
    ux=((a[0]**2+a[1]**2)*(m[1]-c[1])+(m[0]**2+m[1]**2)*(c[1]-a[1])+(c[0]**2+c[1]**2)*(a[1]-m[1]))/d
    uy=((a[0]**2+a[1]**2)*(c[0]-m[0])+(m[0]**2+m[1]**2)*(a[0]-c[0])+(c[0]**2+c[1]**2)*(m[0]-a[0]))/d
    r=math.hypot(a[0]-ux,a[1]-uy)
    if r>rmax: return None
    cross=(m[0]-a[0])*(c[1]-m[1])-(m[1]-a[1])*(c[0]-m[0])
    sa=math.degrees(math.atan2(a[1]-uy,a[0]-ux)); ea=math.degrees(math.atan2(c[1]-uy,c[0]-ux))
    if cross<0: sa,ea=ea,sa
    return ux,uy,r,sa%360,ea%360

def convert(pdf, pn, out, K, X0, Y0, cmap=None):
    cmap = cmap or {}
    P = lambda p:(round((p.x-X0)*K,4), round((Y0-p.y)*K,4))
    doc = ezdxf.new('R2018'); doc.units=6; msp=doc.modelspace(); seen=set()
    for x in fitz.open(pdf)[pn].get_drawings():
        c = col(x)
        if c is None: continue
        name = cmap.get(','.join(map(str,c)), 'C_'+'_'.join(str(int(v*100)) for v in c))
        if name not in seen: doc.layers.add(name); seen.add(name)
        at={'layer':name}
        for it in x['items']:
            if it[0]=='l': msp.add_line(P(it[1]),P(it[2]),dxfattribs=at)
            elif it[0]=='re':
                r=it[1]; msp.add_lwpolyline([P(fitz.Point(r.x0,r.y0)),P(fitz.Point(r.x1,r.y0)),P(fitz.Point(r.x1,r.y1)),P(fitz.Point(r.x0,r.y1))],close=True,dxfattribs=at)
            elif it[0]=='c':
                a=[P(p) for p in it[1:5]]; arc=bez_arc(*a)
                if arc: msp.add_arc((arc[0],arc[1]),arc[2],arc[3],arc[4],dxfattribs=at)
                else: msp.add_lwpolyline(a,dxfattribs=at)
    doc.saveas(out); print('layers:',sorted(seen))

if __name__=='__main__':
    m=sys.argv[1]
    if m=='inv': inventory(sys.argv[2], [int(sys.argv[3])-1] if len(sys.argv)>3 else None)
    elif m=='conv':
        cm=json.load(open(sys.argv[8])) if len(sys.argv)>8 else None
        convert(sys.argv[2],int(sys.argv[3])-1,sys.argv[4],float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]),cm)
