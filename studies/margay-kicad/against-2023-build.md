# Margay's KiCad board against the 2023 build (2026-11-20)

The KiCad board (`Project-Margay/Hardware/KiCAD/Margay.kicad_pcb`, Project-Margay 74eb104) against the files the 50 boards of 2023 were made from (`Production/Margay_3v0_2023-08-01.zip`). Every difference traces to a commit or to an open decision. No board has been fabricated from the KiCad files.

## Results

| Check | Result |
|---|---|
| Placement | 75 parts in the 2023 pick-and-place, all on the KiCad board at the same side; 72 within 0.006 mm at the same rotation |
| Placement, moved on purpose | R2 by 3.139 mm and turned 90 degrees (the June reroute around ISP1, 0af2117); C12 by 0.307 mm (e99b72a, #65) |
| Placement, KiCad only | D4 and C20 (KiCad additions of June 2026) |
| Placement, J1 | Same pads and Gerbers; the rotation reads 0 in KiCad and 180 in Eagle. J1 is the only back-side part whose rotation is not 90 or 270, and the two programs report a mirrored part's rotation by different conventions (KiCad = 180 minus Eagle). A Margay production script must state which convention its back-side file uses |
| Pads, Eagle package against library footprint | Differences only in J2 and J3 (1.016 to 1.1 mm holes, 20e170d, #83) and J4 (USB-C stakes slotted) |
| Copper, top and bottom | Every region over 0.05 mm2 sits in the ISP1 reroute, at C10 and C12 (0402 to 0603, #65), or at J4's slots |
| Solder mask | Bottom: no region apart from the vias. The vias are tented in KiCad and open in Eagle (A1 of the 2026-11-11 audit, open for Andy) |
| Paste | Bottom identical; top differs only at R2, C10, C12 and the reroute |
| Drill | Identical but the 16 terminal holes (1.1 mm, #83), J4's four slots, and two vias of the reroute |
| Outline | 7 segments, same end points; arc midpoints within 0.0004 mm |

## Method

`NW-Status/studies/okapi-hardware-audit/sources/2026-11-11-eagle-conversion-losses/run.sh <workspace> <scratch>` re-runs the Gerber, drill, pad and outline comparison for both boards. Placement: `Project-Okapi/Production/tools/okapi_pos.py` run on the Margay board, against `CAMOutputs/Assembly/PnP_Margay_{front,back}.txt`, with KiCad minus Eagle (123.4286, -120.2056) mm.

One fault of the audit script, not of the board: `inventory.py` names each Eagle package by the footprint of its first KiCad instance, so after C12 became 0603 the thirteen 0402 capacitors are reported as differing from the 0603 footprint. They match their own.
