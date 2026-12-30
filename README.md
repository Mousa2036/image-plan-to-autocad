# image-plan-to-autocad

A Claude skill that turns a hand sketch, photo, scan or PDF floor plan into a clean, layered, dimensioned
AutoCAD drawing (DXF / DWG) and an A3 PDF. Born from two real projects: an 11-page villa PDF redrawn into layered
DWGs, and a 152 m2 apartment drawn from nothing but a hand sketch and a subdivision report. Lessons of both are included.

![example](example_output.png)

## What is inside
- `SKILL.md` - the method: intake, geometry rules, layers, AutoCAD bridge, feedback loop.
- `cadkit.py` - ezdxf + shapely helpers (walls as outlines, openings, door/window blocks, numbering, labels, dims, A3 layout).
- `example_plan.py` / `preview.py` - runnable 2-room example and a DXF to PNG preview.
- `vgfloor.lsp` - AutoCAD LISP template (DXFIN, layout, plot PDF, SAVEAS), reconstructed from a working session; test first.
- `pdf_extract.py` - vector-PDF inventory / calibrate / convert to DXF (colour to layer, Bezier to arcs).
- `workflow.md` - checklist and pitfalls.
- `vector-pdf-lessons.md` - lessons from the 11-page villa PDF project (layers per unit, structural pages, plotting).
- `image-plan-to-autocad.skill` - the packaged skill with the proper `scripts/` and `references/` folders
  (files are flat here; in the package `cadkit.py` etc. live in `scripts/`, `workflow.md` in `references/`).

## Quick start
    pip install ezdxf shapely matplotlib
    python3 -I example_plan.py out.dxf && python3 -I preview.py out.dxf out.png

Units are meters, y-up in CAD. Numbers written on a sketch are the source of truth, not pixels.

## Lessons baked in
Wall gaps snapped to 10 cm (+-3 cm measurement tolerance), walls as outlines not solid fill, room borders never cross
openings, doors/windows numbered bottom to top, dimensions and area text on their own layers, no invented columns,
a new file name for every version.

MIT License. This produces drafts, not engineering sign-off - verify on site.
