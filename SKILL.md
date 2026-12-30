---
name: image-plan-to-autocad
description: Turn a hand sketch, photo, scanned or PDF floor plan (any building, villa, apartment, shop, site) into a clean, layered, dimensioned AutoCAD DXF/DWG plus A3 PDF. Use when someone has only a sketch/photos/permit documents and wants a CAD drawing.
---

# Image / sketch / PDF plan → clean AutoCAD drawing

Built from two real projects: (A) an 11-page vector villa PDF (2 units, annex, structure) redrawn into layered DWGs, and
(B) a 152 m² apartment drawn from a hand sketch + subdivision report. Lessons of BOTH are included. The method works for any plan; the user's *numbers and answers* are the
source of truth, never pixel measurements of a hand sketch.

## 0. Ground rules (always)
- Work on COPIES; never modify originals. Do not install software or change system settings without approval.
- Never claim a DWG/PDF exists unless you created AND opened/inspected it. Report access problems immediately.
- Do not redesign and do not invent dimensions; mark estimates as estimates and list them for the user.
- Show a preliminary result early and iterate in numbered versions (v1, v2…). **Never overwrite**: new file name
  per version (an open/locked PDF fails to overwrite). Ask before irreversible engineering decisions.
- Reply in the user's language; drawing text in English unless told otherwise.

## 1. Intake – identify the source type
| Source | Method |
|---|---|
| Vector PDF (CAD export) | `scripts/pdf_extract.py` (inventory, calibrate, colour→layer, Bézier→arc). Text may be glyph outlines. Pages can have shifted grids – verify against dimension text. Full method: `references/vector-pdf-lessons.md`. |
| Raster photo / scan | Use as visual reference only. Read the written numbers. Pixel scale is unreliable in hand sketches (walls drawn slanted). |
| Hand sketch with numbers | Numbers = clear (net) distances between walls; **the orientation of the written number tells which wall/direction it measures**. Ignore scribbles. Ask which zone is which room (user numbers zones 1..n → names). |
| Official report / permit | Gives the unit outline, area and often room *names/topology without sizes* – use for the envelope and area check. |
| Old DWG | Read via DXFOUT as reference for names/topology only; do not trust its sizes if the user says so. |
Ask a short question card for: which unit if several, wall thicknesses, units, language, output folder, tolerance for
sketch error. Common defaults (Saudi block + cement): exterior 20 cm, interior 10 cm; doors as 90° arcs; windows as
thin rectangles; numbers in cm; assume sketch numbers are ±3 cm off.

## 2. Geometry method (scripts/cadkit.py)
1. Outline polygon from the official limits (check polygon area vs official area; report the difference).
2. Rooms as **clear rectangles** from the written numbers (`rooms=[(key,name,x0,y0,x1,y1)]`, sketch frame y-down).
3. `snap_gaps()` – force facing rooms to exactly 10 cm of wall (moves each edge ≤5 cm). `gap_report()` lists gaps that
   still differ (e.g. a 35 cm wall = probably a column/shaft) → tell the user, assume 10 cm if they do not know.
4. Walls = (outer buffer ring ∪ everything not a room); draw as **outline polylines, no solid fill** (solid black
   looked ugly). Layers A-WALL-EXT / A-WALL-INT, same colour, different lineweight.
5. Openings: `cut()` the wall (±0.15 m flat-cap strip) for doors, open passages and windows. Open plan / archways = cut
   with no door block. Room-border lines (non-plot layer A-ROOM) must **never run through openings** – split them.
6. Door = block (leaf perpendicular + quarter arc, hinge at origin, mirror with yscale −1). Window = block (wall-thick
   rectangle + 2 glazing lines). A glass door to a corridor is drawn as a window. Number doors/windows **bottom→top,
   then left→right**, tags (circle / rectangle) on a separate A-TEXT-* layer, ATTDEF `NO` inside each block, export CSV.
7. Text: room name + area on separate layers; rotate 90° in narrow rooms; no "(?)" in names – use the best name and
   list uncertainty in the report. Dimensions on their OWN layers (users often freeze them); only for rooms ≥2.2 m so
   text never collides; do not dimension store/bath/corridors.
8. Do not add columns/structure you cannot source (white solid hatch blocks looked like errors and were rejected).

## 3. Layers, styles, sheet
ByLayer colours, one dimension style (ARCH-100, text 0.2 m at 1:100), 1:1 model space in meters, print layout with
title block. Layer scheme: `A-WALL-EXT, A-WALL-INT, A-DOOR, A-WINDOW, A-DIM, A-DIM-ROOM, A-TEXT-ROOM, A-TEXT-AREA,
A-TEXT-DOOR, A-TEXT-WINDOW, A-ROOM (non-plot), A-BOUNDARY, A-TITLE, A-VIEWPORT`; prefix per unit (`VILLA-01-…`,
`APT-02-…`) for multi-unit projects, `COMMON` for shared. Structural pages: neutral `S-…` layer names.
Portrait A3, printable ≈287×400 mm, 1:100 = 10XP when drawing in meters.

## 4. Bridge to AutoCAD (when a CAD tool/MCP is connected)
Generate DXF in the sandbox with ezdxf (R2018), push to the user's folder with the device bridge, then open in
AutoCAD. With the JAC AutoCAD MCP: `system execute_lisp` works; `(command "_.OPEN")` does not; DXFIN only into an
erased drawing and it does not import layouts → `scripts/vgfloor.lsp` rebuilds layout + plots + SAVEAS 2018.
Stage the resulting PDF back, rasterise a crop with pymupdf and LOOK at it before reporting. If no CAD is connected,
deliver DXF + PDF made with ezdxf/matplotlib and say the DWG was not created.

## 5. Feedback loop (what users actually objected to)
Missing/extra doors and windows, window on the wrong wall, walls uneven or in different colours, doors cutting room
borders, unwanted white column blocks, overlapping text, dimension layer. After each version list *only what changed*,
ask one precise question about the least certain item, and keep a CSV of door/window numbers per version.

## 6. Deliverables
DXF + DWG + A3 PDF (+PNG), `*_door_window_numbers.csv`, `*_rooms.csv` (clear size, area), layer table, short report
(assumptions, estimates, unresolved points). Files in the user's requested folder, named `Name_vN.ext`.
See `references/workflow.md` for the checklist and `scripts/example_plan.py` for a runnable minimal example.

## 7. Project A essentials (vector PDF, multi-page, multi-unit)
- Colour = discipline → layer; calibrate K from a dimension; fix shifted grids; glyph-outline text → real TEXT.
- Layers per unit (`VILLA-01`, `VILLA-02`, `APT-01`, `APT-02`, `COMMON`) × type; structural `S-AUX-*`/`S-TEXT-*`.
- Convert foreign marks (Arabic «ع» → `C`), approve labels first; skip decorative hatches the user did not ask for.
- Build blocks (one per door/window type), no duplicate/open lines, polylines not loose lines, one dimension style.
- Structural / rebar / notes pages: line-work polylines, reference only. Always run QC and produce layer table + report.
- Read `references/vector-pdf-lessons.md` before starting any PDF-based job.
