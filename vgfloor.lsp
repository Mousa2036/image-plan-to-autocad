;;; vgfloor.lsp - TEMPLATE reconstructed from a working session; test before trusting.
;;; (vgfloor "in.dxf" "out.dwg" "out.pdf")  : DXFIN into an erased drawing, build A3 layout, plot PDF, SAVEAS 2018.
;;; Facts learned: (command "_.OPEN") fails via the bridge; DXFIN only works on erased model space and does NOT import
;;; layouts, so the layout/viewport/title block are rebuilt here. Always plot to a NEW pdf name (locked files fail).
(defun vgfloor (dxf dwg pdf / )
  (setvar "FILEDIA" 0) (setvar "CMDECHO" 0)
  (command "_.ERASE" "_ALL" "") (command "_.PURGE" "_ALL" "*" "_N")
  (command "_.DXFIN" dxf)
  (command "_.ZOOM" "_E")
  ;; layout: portrait A3, title block block "A3-TITLE" (exists in the DXF), viewport 3,33 -> 284,397
  (command "_.LAYOUT" "_S" "A3-1-100")
  (command "_.-INSERT" "A3-TITLE" "0,0" 1 1 0)
  (command "_.MVIEW" "3,33" "284,397")
  (command "_.MSPACE") (command "_.ZOOM" "_C" "10,15" 36.4) (command "_.ZOOM" "10XP") (command "_.PSPACE")
  (command "_.-PLOT" "_Y" "" "DWG To PDF.pc3" "ISO expand A3 (297.00 x 420.00 MM)" "_M" "_P" "_N" "_L" "_N" "monochrome.ctb" "_Y" "_A" pdf "_N" "_Y")
  (command "_.SAVEAS" "2018" dwg)
  (list dwg (vl-file-size pdf)))
