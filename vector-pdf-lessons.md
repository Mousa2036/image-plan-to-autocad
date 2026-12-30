# Lessons from project A – redrawing an 11-page vector PDF (villa, 2 units + annex + structure)

Brief: redraw every page of a CAD-exported A3 PDF as professional DXF/DWG: layers per unit and per type, ByLayer
colours, one dimension style, 1:1 model space in metres, polylines + blocks (no duplicate/open lines), a print layout.
Do not invent dimensions, do not redesign, keep the original untouched, ask before engineering decisions.

## Extraction
- `page.get_drawings()` gives exact vector paths. **Colour = discipline**: map each stroke colour to a layer
  (walls, doors, windows, dims, stairs, columns…). Inventory colours first (`pdf_extract.py inv`).
- Calibrate scale from a dimension read on the sheet (e.g. 20 m = 536.64 pt → K = 20/536.64 m/pt). Report residual.
- Text is often **glyph outlines, not text** (`words=0`). Cluster nearby paths into glyph groups, identify by shape
  (size + point count), then replace with real TEXT. Unresolved clusters: ask, or place a manual TEXT and flag it.
- Door swings are Béziers → fit a circle through start/mid/end (`bez_arc`), keep only radius ≤ ~6 m.
- Door/window components = clusters of blue strokes with an arc; classify clusters to build **one block per type**.
- Grids can be shifted on one page (page 1 was +1.5 m): compare against dimension chains and correct.
- Split units by x position (left/right of the centre axis → VILLA-01 / VILLA-02, centre line → COMMON). For an
  annex holding two apartments the user chose: left half = APT-01, right half = APT-02.
- Never import hatches blindly: the red annex hatch behind a room was NOT drawn (user-approved).

## Output rules agreed with the user
- Layer scheme per unit + type; structural layers named neutrally `S-AUX-*`, structural text `S-TEXT-*`.
- Arabic structural marks (e.g. «ع» for column) → English "C", "C1", "C2" with approval; English text everywhere.
- Door/window blocks numbered bottom→top per section; labels like "GROUND FLOOR ROOF", "MASHAB / WATER TANK" approved.
- Rebar schedules and general-notes pages: keep as polyline line-work, reference only, no PDF.
- Deliver per page: DXF + DWG + A3 PDF (+PNG), then Layer table CSV (59 layers) and a short report; run QC
  (duplicate/open lines, layer on ByLayer, entity counts, PDF size A3) before saying done.

## Plot / AutoCAD facts (AutoCAD 2023 via JAC MCP)
- Usable layout 287×400 mm portrait, 1:100 = 10XP in metre units. PDF device `DWG To PDF.pc3`, `monochrome.ctb`.
- DXFIN only into an erased model space, does not import layouts → rebuild layout + title block block `A3-TITLE`.
- `_.OPEN` is unavailable through the bridge; SAVEAS 2018. Re-plot to a new file name (locked PDFs fail).

## Process lessons (both projects)
- Show a first result early, iterate in versions, never overwrite, ask only the questions a wrong guess would make
  expensive, and state clearly what was estimated. Users judge against their best previous drawing – copy its rules.
- Rasterise and LOOK at every PDF page before reporting; previews of the DXF are not the printed result.
