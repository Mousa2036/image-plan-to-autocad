"""Minimal end-to-end example (2 rooms). Copy and edit. python3 -I example_plan.py out.dxf"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cadkit import *
doc,msp = new_doc()
# 1) outline from official/measured limits (sketch frame, y down)  -> CAD
raw=[(0,0),(8,0),(8,5),(0,5)]; P=flip(raw,10-4,17.5)
B=Polygon(P)
# 2) rooms = CLEAR sizes (net between walls), sketch frame y down: key,name,x0,y0,x1,y1  (ext wall 0.20 -> start at 0.20)
rooms=[('R1','BEDROOM',0.20,0.20,3.90,4.80),('R2','LIVING',4.00,0.20,7.80,4.80)]
rooms=snap_gaps(rooms)
rooms_cad=[(k,n,x0+6,17.5-y1,x1+6,17.5-y0) for k,n,x0,y0,x1,y1 in rooms]   # same frame change as flip(...)
poly={k:box(x0,y0,x1,y1) for k,n,x0,y0,x1,y1 in rooms_cad}
ext,inte = walls(B, poly)
# 3) openings: door between rooms (cut wall), window in exterior wall
inte = cut(inte,(9.95,16.0),(0,1),0.9)          # wall centre line at x=9.95
ext  = cut(ext,(11.0,17.4),(1,0),1.2,half=0.15)  # window cut
draw_poly(msp,ext,'A-WALL-EXT'); draw_poly(msp,inte,'A-WALL-INT')
msp.add_lwpolyline(P,close=True,dxfattribs={'layer':'A-BOUNDARY'})
# 4) blocks + tags
door_block(doc,'D01',0.9); window_block(doc,'W01',1.2)
msp.add_blockref('D01',(9.95,16.0),dxfattribs={'layer':'A-DOOR','rotation':90})
msp.add_blockref('W01',(11.6,17.4),dxfattribs={'layer':'A-WINDOW'})
tag(msp,(10.4,15.5),'D01')
# 5) labels, dims, layout
label_rooms(msp,rooms_cad); room_dims(msp,rooms_cad); unit_dims(msp,P)
add_layout_a3(doc,(10,15),'EXAMPLE','FLOOR PLAN',date='')
doc.saveas(sys.argv[1] if len(sys.argv)>1 else 'example.dxf'); print('ok')
