# Checklist
1. Intake: list files, view every image/PDF page (rasterise PDFs), identify source type (SKILL.md §1).
2. Ask ONE question card: unit/scope, wall thickness, tolerance, language, output folder, who names the rooms.
3. Outline first (v1) → check area vs official → get approval.
4. Room layout (clear sizes) → interior walls → openings → blocks → text → dims → layout → PDF.
5. Render crop of the PDF, inspect: openings really open? text overlaps? colours uniform? numbering order?
6. Report: what changed, estimates, remaining questions. New version number every time.
7. Wrap-up: layer table, report, CSVs.

## Interpretation rules from the sketch
- Written number orientation ↔ measured wall. Numbers are clear sizes between wall faces.
- A big window with a door drawn as a wall-elevation section is NOT a plan element: ask what it is.
- Sketch zone numbers 1..n: ask the user for names; a small unclear zone may be a closet/passage.
- Neighbour-unit plans in a report may be mirrored for the user's unit: confirm before assuming.
- Sum of widths vs outer width gives the average wall thickness; use it to sanity-check numbers.

## Known pitfalls
- ezdxf: run python with `-I`; use R2018; units meters; text style needs a TTF (arial.ttf).
- Linear dims: `.render()` is required; place on separate layer.
- A hatch/solid on a dark ACI-7 background shows white – avoid unless sourced.
- Plot: monochrome.ctb, ISO expand A3, portrait; plot to a fresh PDF name.
- Door numbering/tags: keep a CSV so renumbering after deletions is traceable.
