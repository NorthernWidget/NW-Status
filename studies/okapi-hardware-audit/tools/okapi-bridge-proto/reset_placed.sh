#!/bin/bash
# Rebuild the "placed, not routed" board from the committed one: place the new parts, link them to the schematic,
# give their pads the schematic's nets. Run from anywhere; the board is Project-Okapi's working copy.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
OK=/home/awickert/Dropbox/NorthernWidget/github/Project-Okapi; K=$OK/Hardware/KiCAD-10import; T=$OK/../NW-Tests/kicad
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
git -C $OK show HEAD:Hardware/KiCAD-10import/Okapi.kicad_pcb > $K/Okapi.kicad_pcb
(cd $HERE && python3 pcb_bridge.py place $K/Okapi.kicad_pcb 2>&1 | grep -v "Debug\|swig" | tail -1)
kicad-cli pcb upgrade --force $K/Okapi.kicad_pcb >/dev/null 2>&1
kicad-cli sch export netlist --format kicadxml -o $W/net.xml $K/Okapi.kicad_sch >/dev/null 2>&1
python3 $T/link_paths.py $W/net.xml $K/Okapi.kicad_pcb --values --fields | tail -1
python3 $T/rename_nets.py $W/net.xml $K/Okapi.kicad_pcb --assign-unconnected --pads U46,XTAL2,C62,C63,C64,U29,U42 | tail -1 | cut -c1-120
python3 - "$K/Okapi.kicad_pcb" <<'PY'
import sys
p=sys.argv[1]; t=open(p,encoding='utf-8').read()
i=t.index('(property "Reference" "U46"'); s=t.rfind('\n\t(footprint ',0,i); e=t.index('\n\t(footprint ',i)
blk=t[s:e]; a='(property "Datasheet" ""'
assert blk.count(a)==1
open(p,'w',encoding='utf-8').write(t[:s]+blk.replace(a,'(property "Datasheet" "https://www.nxp.com/docs/en/data-sheet/SC16IS752_SC16IS762.pdf"')+t[e:])
PY
kicad-cli pcb upgrade --force $K/Okapi.kicad_pcb >/dev/null 2>&1
git -C $OK show HEAD:Hardware/KiCAD-10import/Okapi.kicad_pro > $K/Okapi.kicad_pro
echo "board reset to placed, not routed"
