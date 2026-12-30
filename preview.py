"""python3 -I preview.py in.dxf out.png [xmin,ymin xmax,ymax]  -> quick matplotlib render of a DXF (layers coloured, non-plot layers off)"""
import sys, ezdxf, matplotlib; matplotlib.use('Agg')
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib.pyplot as plt
doc=ezdxf.readfile(sys.argv[1]); fig=plt.figure(figsize=(14,14)); ax=fig.add_axes([0,0,1,1]); ax.set_facecolor('white')
Frontend(RenderContext(doc),MatplotlibBackend(ax)).draw_layout(doc.modelspace())
ax.set_aspect('equal'); fig.savefig(sys.argv[2],dpi=120)
