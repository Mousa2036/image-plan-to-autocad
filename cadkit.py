"""cadkit - small ezdxf helpers for turning a measured/hand-drawn plan into a clean DXF.
Units: meters. Coordinates: x right, y UP (convert sketch y-down with flip()).
Usage: see example_plan.py. Run python with -I.
"""
import math, csv
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

LAYERS = {  # name: (aci color, lineweight 1/100mm, plot)
 'A-BOUNDARY':(7,50,1),'A-WALL-EXT':(2,35,1),'A-WALL-INT':(2,25,1),'A-DOOR':(30,18,1),'A-WINDOW':(4,18,1),
 'A-DIM':(3,18,1),'A-DIM-ROOM':(3,13,1),'A-ROOM':(8,13,0),'A-TEXT-ROOM':(3,13,1),'A-TEXT-AREA':(2,13,1),
 'A-TEXT-DOOR':(4,13,1),'A-TEXT-WINDOW':(3,13,1),'A-COLUMN':(7,25,1),'A-NOTE':(4,13,1),'A-TITLE':(7,35,1),'A-VIEWPORT':(8,13,0)}

def new_doc(prefix=''):
    doc = ezdxf.new('R2018', setup=True); doc.units = 6
    if 'ARCH-TXT' not in doc.styles: doc.styles.add('ARCH-TXT', font='arial.ttf')
    for n,(c,lw,p) in LAYERS.items():
        l = doc.layers.add(prefix+n, color=c); l.dxf.lineweight = lw; l.dxf.plot = p
    ds = doc.dimstyles.new('ARCH-100')
    for k,v in dict(dimtxt=0.2,dimasz=0.1,dimtsz=0.07,dimblk='',dimclrd=3,dimclrt=3,dimtxsty='ARCH-TXT',dimdec=2,
                    dimdsep=46,dimzin=0,dimexo=0.05,dimexe=0.1,dimgap=0.05,dimtad=1).items(): ds.dxf.set(k, v)
    return doc, doc.modelspace()

def flip(pts, dx=0, dy=0):
    """sketch frame (y down) -> CAD (y up): (x+dx, dy-y)"""
    return [(x+dx, dy-y) for x,y in pts]

def snap_gaps(rooms, wall=0.10, tol=0.12):
    """rooms: list of (key,name,x0,y0,x1,y1) in a y-DOWN frame. Gaps between facing rooms within `tol` of
    `wall` are set to exactly `wall` by moving both edges half the difference (measurement-tolerance fix)."""
    R=[list(r) for r in rooms]
    for i,a in enumerate(R):
        for j,b in enumerate(R):
            if i==j: continue
            if a[4]<b[2] and min(a[5],b[5])-max(a[3],b[3])>0.3:
                g=b[2]-a[4]
                if 0.04<abs(g-wall)<=tol and g>0.04: d=(g-wall)/2; a[4]+=d; b[2]-=d
            if a[5]<b[3] and min(a[4],b[4])-max(a[2],b[2])>0.3:
                g=b[3]-a[5]
                if 0.04<abs(g-wall)<=tol and g>0.04: d=(g-wall)/2; a[5]+=d; b[3]-=d
    return [tuple(r) for r in R]

def gap_report(rooms, lo=0.04, hi=0.5):
    """list wall gaps still != 0.10 so the user can be told about them"""
    out=[]
    for a in rooms:
        for b in rooms:
            if a is b: continue
            if a[4]<b[2] and min(a[5],b[5])-max(a[3],b[3])>0.3 and lo<b[2]-a[4]<hi: out.append((a[0],b[0],'x',round(b[2]-a[4],3)))
            if a[5]<b[3] and min(a[4],b[4])-max(a[2],b[2])>0.3 and lo<b[3]-a[5]<hi: out.append((a[0],b[0],'y',round(b[3]-a[5],3)))
    return [g for g in out if abs(g[3]-0.10)>0.005]

def walls(boundary, rooms_poly, ext_t=0.20):
    """boundary: outer unit polygon (outer face of ext walls). rooms_poly: {key: Polygon} clear room areas.
    Returns (exterior_wall_geom, interior_wall_geom)."""
    inner = boundary.buffer(-ext_t, join_style=2)
    ext = boundary.difference(inner)
    rooms_u = unary_union(list(rooms_poly.values()))
    return ext.difference(rooms_u), inner.difference(rooms_u)

def cut(geom, center, direction, width, half=0.15):
    """open a door/passage/window in a wall: remove a flat-cap strip +-half around the wall centre line"""
    dx,dy = direction; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    p0=(center[0],center[1]); p1=(center[0]+dx*width, center[1]+dy*width)
    return geom.difference(LineString([p0,p1]).buffer(half, cap_style=2))

def draw_poly(msp, geom, layer):
    polys = geom.geoms if hasattr(geom,'geoms') else [geom]
    for p in polys:
        if p.is_empty or p.area<1e-4: continue
        msp.add_lwpolyline(list(p.exterior.coords)[:-1], close=True, dxfattribs={'layer':layer})
        for h in p.interiors: msp.add_lwpolyline(list(h.coords)[:-1], close=True, dxfattribs={'layer':layer})

def door_block(doc, name, w, layer='A-DOOR'):
    """leaf = thin rectangle perpendicular to the wall (open 90 deg) + quarter arc. Hinge at (0,0), leaf along +y,
    arc from hinge sweeping to +x. Insert with rotation = wall direction, yscale -1 to mirror the swing side."""
    b = doc.blocks.new(name)
    b.add_lwpolyline([(0,0),(0.04,0),(0.04,w),(0,w)], close=True, dxfattribs={'layer':layer})
    b.add_arc((0,0), w, 0, 90, dxfattribs={'layer':layer})
    b.add_attdef('NO', (0,0), height=0.1, dxfattribs={'layer':layer, 'invisible':1})
    return b

def window_block(doc, name, w, layer='A-WINDOW', t=0.20):
    """plan window: wall-thickness rectangle + two glazing lines; centred on (0,0) along x"""
    b = doc.blocks.new(name)
    b.add_lwpolyline([(-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2)], close=True, dxfattribs={'layer':layer})
    for y in (-0.035,0.035): b.add_line((-w/2,y),(w/2,y), dxfattribs={'layer':layer})
    return b

def tag(msp, pos, text, layer_c='A-TEXT-DOOR', r=0.28, rot=0):
    msp.add_circle(pos, r, dxfattribs={'layer':layer_c})
    msp.add_text(text, height=0.15, rotation=rot, dxfattribs={'layer':layer_c,'style':'ARCH-TXT'}).set_placement(pos, align=TA.MIDDLE_CENTER)

def number_bottom_to_top(items):
    """items: [(name,(x,y,...))...] in CAD (y up). Numbering = bottom to top, then left to right."""
    return sorted(items, key=lambda it:(round(it[1][1],2), it[1][0]))

def label_rooms(msp, rooms_cad, narrow_limit=1.6, shifts=None):
    """rooms_cad: (key,name,x0,y0,x1,y1) in CAD frame (y up). Long text -> rotated 90 deg in narrow rooms.
    Area text sits on its own layer (A-TEXT-AREA) so it can be frozen."""
    shifts = shifts or {}; rows=[]
    for k,nm,x0,y0,x1,y1 in rooms_cad:
        w,h=x1-x0,y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2
        dx,dy=shifts.get(k,(0,0)); cx+=dx; cy+=dy
        th = 0.2 if w>2.2 else 0.11
        if w<narrow_limit and h>w:
            for txt,lay,off,ht in [(nm,'A-TEXT-ROOM',-0.10,th),(f'{w*h:.2f} m2','A-TEXT-AREA',0.10,th*0.85)]:
                msp.add_text(txt,height=ht,rotation=90,dxfattribs={'layer':lay,'style':'ARCH-TXT'}).set_placement((cx+off,cy),align=TA.MIDDLE_CENTER)
        else:
            msp.add_text(nm,height=th,dxfattribs={'layer':'A-TEXT-ROOM','style':'ARCH-TXT'}).set_placement((cx,cy+0.12),align=TA.MIDDLE_CENTER)
            msp.add_text(f'{w*h:.2f} m2',height=th*0.85,dxfattribs={'layer':'A-TEXT-AREA','style':'ARCH-TXT'}).set_placement((cx,cy-0.12),align=TA.MIDDLE_CENTER)
        rows.append((k,nm,round(w,3),round(h,3),round(w*h,2)))
    return rows

def room_dims(msp, rooms_cad, min_size=2.2, skip=()):
    """clear-size dimensions on their own layer, only for rooms big enough that text will not collide"""
    for k,nm,x0,y0,x1,y1 in rooms_cad:
        if k in skip or (x1-x0)<min_size or (y1-y0)<min_size: continue
        msp.add_linear_dim(base=(x0,y1-0.45),p1=(x0,y1),p2=(x1,y1),angle=0,dimstyle='ARCH-100',dxfattribs={'layer':'A-DIM-ROOM'}).render()
        msp.add_linear_dim(base=(x0+0.45,y0),p1=(x0,y0),p2=(x0,y1),angle=90,dimstyle='ARCH-100',dxfattribs={'layer':'A-DIM-ROOM'}).render()

def unit_dims(msp, pts, layer='A-DIM', offset=0.8, min_len=1.8):
    n=len(pts); cx=sum(p[0] for p in pts)/n; cy=sum(p[1] for p in pts)/n
    for i in range(n):
        a,b=pts[i],pts[(i+1)%n]
        if math.dist(a,b)<min_len: continue
        horiz=abs(a[1]-b[1])<1e-6; mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        off=(0,offset if my>cy else -offset) if horiz else (offset if mx>cx else -offset,0)
        msp.add_linear_dim(base=(mx+off[0],my+off[1]),p1=a,p2=b,angle=0 if horiz else 90,dimstyle='ARCH-100',dxfattribs={'layer':layer}).render()

def title_block(l, project, drawing, note='DRAFT - verify on site', date='', scale='1 : 100  (A3)', units='METERS'):
    def L(pts,w,close=False): l.add_lwpolyline(pts,close=close,dxfattribs={'layer':'A-TITLE','lineweight':w})
    def T(x,y,t,h=4): l.add_text(t,height=h,dxfattribs={'layer':'A-TITLE','style':'ARCH-TXT'}).set_placement((x,y),align=TA.LEFT)
    L([(1,1),(286,1),(286,399),(1,399)],50,True); L([(1,1),(286,1),(286,31),(1,31)],35,True)
    for x in (100,180,230): L([(x,1),(x,31)],25)
    L([(1,16),(286,16)],25)
    T(4,26.5,'PROJECT',2.2);T(4,19.5,project,5);T(4,11.5,'DRAWING',2.2);T(4,4.5,drawing,5)
    T(103,26.5,'NOTE',2.2);T(103,19.5,note,3.5);T(103,11.5,'SCALE',2.2);T(103,4.5,scale,5)
    T(183,11.5,'DATE',2.2);T(183,4.5,date,5);T(233,11.5,'UNITS',2.2);T(233,4.5,units,5);T(233,26.5,'REV',2.2);T(233,19.5,'0',5)

def add_layout_a3(doc, center, project, drawing, **kw):
    """portrait A3 layout 'A3-1-100'. Printable ~287x400 mm so 1:100 = 10XP; viewport height 36.4 m."""
    lay = doc.layouts.new('A3-1-100')
    lay.page_setup(size=(297,420),margins=(10,5,10,5),units='mm',scale=(1,1),rotation=0,name='A3-1-100',device='DWG To PDF.pc3')
    title_block(lay, project, drawing, **kw); title_block(doc.blocks.new('A3-TITLE'), project, drawing, **kw)
    lay.add_viewport(center=(143.5,215),size=(281,364),view_center_point=center,view_height=36.4,dxfattribs={'layer':'A-VIEWPORT'})
    return lay
