# Check 5: Margay production script

Status: COMPLETE

Margay now has a production script, `Project-Margay/Production/make_production.sh <tag> <date>`, modeled on Okapi's. It writes `Production/Margay_<tag>_<date>.zip` (nine Gerbers, the Gerber job file, plated and non-plated Excellon, and top and bottom placement) and `Production/Margay_BoM_<tag>_<date>.csv`. It refuses to build today: the board has two DRC errors, both courtyard overlaps at C10. With the gate bypassed in a scratch copy, every output builds; the placement lands on the 2023 pick-and-place within Eagle's rounding for every unmoved part, and every BoM difference from the 2026-11-04 Eagle BoM traces to a commit. One BoM fault was found: J2 and J3 carry Phoenix part numbers with On Shore's maker and Digi-Key numbers.

All work at Project-Margay 74eb104, kicad-cli 10.0.8, 2026-12-10. Nothing in the repository was committed; nothing dated was written into `Production/`.

## Files written (new, uncommitted)

| File | Role |
|---|---|
| `Project-Margay/Production/make_production.sh` | The build. DRC gate, Gerbers, drill, placement, zip, BoM |
| `Project-Margay/Production/tools/kicad_pos.py` | Placement files. Okapi's `okapi_pos.py` with the output name taken from the board file |

## What the script does

1. `cd` to the repository root; usage check (exit 2 without both arguments).
2. **DRC gate**: `kicad-cli pcb drc --severity-error --exit-code-violations Hardware/KiCAD/Margay.kicad_pcb`. On any error it prints the report and exits 1 before anything is written. Okapi's script stops the same way (through `set -e`) but prints nothing; printing the report is my addition, a proposal, and does not loosen the gate.
3. Gerbers, Okapi's layers: `F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts`, with `--subtract-soldermask` (Okapi 44dad1d).
4. Drill as Okapi's: `--excellon-separate-th --format excellon -u mm` (plated and non-plated files).
5. Placement with `tools/kicad_pos.py` (below).
6. Zip into `Production/Margay_<tag>_<date>.zip` (folder `Margay_<tag>/`).
7. BoM: `kicad-cli sch export bom`, Okapi's fields, labels and grouping unchanged.
8. Lists the zip.

Vias: the board sets `(tenting (front yes) (back yes))` (verified, grep of Margay.kicad_pcb); the script does not touch it.

### Placement and the back-side convention

`kicad_pos.py` places each part with at least one SMD pad at the center of the box through its SMD pad centers, as Eagle's export did, in KiCad's absolute coordinates (y negated, as kicad-cli writes). Rotation is KiCad's on both sides, as pcbnew and `kicad-cli pcb export pos` report it, written in (-180, 180]. **On the back this is not Eagle's number: a part flipped to the back reads 180 minus Eagle's rotation.** J1 reads 0 here and 180 in the 2023 `PnP_Margay_back.txt`. Both the script header and `kicad_pos.py` header say so.

Verified, pcbnew `GetOrientationDegrees()` and `kicad-cli pcb export pos --side back`:

| Ref | pcbnew | kicad-cli | kicad_pos.py | Eagle 2023 back |
|---|---|---|---|---|
| J1 | 0.0 | 0.000000 | 0.000000 | 180.00 |
| JP1 | -90.0 | -90.000000 | -90.000000 | 270.00 |
| JP2 | 90.0 | 90.000000 | 90.000000 | 90.00 |

LOGO1 is also on the back but excluded from position files (verified, pcbnew `IsExcludedFromPosFiles()` True).

Why not kicad-cli's own placement (verified, same comparison): kicad-cli places J4 7.3550 mm and J1 10.8750 mm from their pad centers (footprint origins), Q1 and Q2 0.0500 mm and U2 0.0453 mm, and also lists H1, H2, ISP1, J2 and J3, which have no SMD pads and were not in the 2023 pick-and-place.

### Reuse of Okapi's position script

`okapi_pos.py` cannot serve Margay unchanged: it hard-codes the output names `Okapi-top-pos.csv` and `Okapi-bottom-pos.csv`. `kicad_pos.py` differs from it only in the docstring, one comment, and the output name taken from the board file's stem (verified, `diff`). **Run on Okapi's board it writes byte-identical files to okapi_pos.py** (verified, `cmp`; sha256 `cd03a1b3...` top with 228 parts, `f7a20087...` bottom with 7). So one script serves both boards.

Proposal on where a shared copy lives (Andy's call, not done; Okapi's file is untouched):
- (a) Canonical copy in `NW-Tests/kicad/kicad_pos.py` beside the other KiCad scripts, with a byte-identical copy in each board's `Production/tools/` so each repository builds its fab package from one clone. Cost: Okapi's `make_production.sh` changes one line and `okapi_pos.py` is replaced; a check (cmp of the copies) has to live somewhere.
- (b) Each board's script calls the NW-Tests copy directly. Cost: Project-Margay and Project-Okapi can no longer build their fab files without NW-Tests checked out beside them.
- I recommend (a): the fab package should be reproducible from the board's own repository.

## Tests

### Test 1: the gate refuses the real board (verified)

`Production/make_production.sh 4v0b 2026-12-10` in the repository: printed the DRC report (the two errors below), **exit 1**. `ls Production/` before and after: identical. With no arguments: `usage: Production/make_production.sh <tag> <date>`, exit 2.

### Test 2: the pipeline with the gate bypassed (verified)

A temporary copy, `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/production-test/make_production_bypass.sh`, differs from the repository script in three places only (verified, `diff`): the `cd` line also sets `OUT` to the scratch directory, the DRC line echoes `BYPASSED DRC GATE, exit $?` instead of stopping, and the zip and BoM go to `$OUT`. Output: `BYPASSED DRC GATE, exit 5`, nine Gerbers plotted, two drill files, `top 74`, `bottom 3`, BoM written, exit 0. `Production/` unchanged afterwards.

Outputs in `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/production-test/out/`: `Margay_4v0b_2026-12-10.zip` (64744 bytes, 15 entries, 301051 bytes unpacked) and `Margay_BoM_4v0b_2026-12-10.csv` (5218 bytes, 44 lines plus header).

Silkscreen with the mask subtracted (verified): the F.SilkS Gerber from the script holds a clear-polarity (`LPC`) block and is 67057 bytes; exported without `--subtract-soldermask` it has none and is 51868 bytes.

### Test 3: Gerbers against the 2023 package (verified, X2 `TF.FileFunction` and job files)

| 2023 (Eagle 9.6.2) | Script (KiCad 10.0.8) | Function |
|---|---|---|
| copper_top.gbr | Margay-F_Cu.gtl | Copper,L1,Top |
| copper_bottom.gbr | Margay-B_Cu.gbl | Copper,L2,Bot |
| solderpaste_top.gbr | Margay-F_Paste.gtp | Paste,Top |
| solderpaste_bottom.gbr | Margay-B_Paste.gbp | Paste,Bot |
| silkscreen_top.gbr | Margay-F_Silkscreen.gto | Legend,Top |
| silkscreen_bottom.gbr | Margay-B_Silkscreen.gbo | Legend,Bot |
| soldermask_top.gbr | Margay-F_Mask.gts | Soldermask,Top |
| soldermask_bottom.gbr | Margay-B_Mask.gbs | Soldermask,Bot |
| profile.gbr | Margay-Edge_Cuts.gm1 | Profile |
| gerber_job.gbrjob | Margay-job.gbrjob | job |

Nine Gerber layers in each, one-for-one, plus a job file. The 2023 Gerbers carry no X2 file-function attribute. Job files: LayerNumber 2 in both. BoardThickness 1.671119 in 2023, 1.6 in KiCad. Size 50.145 x 30.404 mm in 2023, 50.195 x 30.454 in KiCad (interpretation, unchecked: the 0.05 mm is the outline's line width, which KiCad includes). The KiCad job and every Gerber carry `TF.ProjectId,Margay,...,2.2`, from the board's title block `(rev "2.2")` `(date "2024-11-01")` (bedd04a).

### Test 4: drill counts against 2023 (verified, `drill_counts.py` in the scratch `tools/`)

| Diameter (mm) | 2023 drill_1_16.xln | KiCad PTH | KiCad NPTH |
|---|---|---|---|
| 0.254 | 24 | 22 | – |
| 0.300 | 81 | 81 | – |
| 0.350 | 15 | 15 | – |
| 0.600 | 4 | 4 slots | – |
| 0.650 | 2 | – | 2 |
| 1.016 | 16 | – | – |
| 1.020 | 6 | 6 | – |
| 1.100 | 1 | 16 | 1 |
| 1.600 | 1 | – | 1 |
| 2.946 | 2 | – | 2 |
| Total | 152 | 140 holes + 4 slots | 6 |

Every difference is one already traced in `margay-kicad/against-2023-build.md`: the sixteen terminal holes 1.016 to 1.1 mm (20e170d, #83), J4's four 0.6 mm holes now slots, and two fewer 0.254 mm vias (the ISP1 reroute). The 2023 file is one file for plated and non-plated holes; the script writes them separately, as Okapi's does.

### Test 5: placement against the 2023 pick-and-place (verified, `cmp_pnp.py` in the scratch `tools/`)

KiCad minus Eagle offset (123.4286, -120.2056) mm; top rotations compared directly, bottom as KiCad = 180 minus Eagle.

| Side | KiCad parts | Eagle parts | Common | Eagle only | KiCad only |
|---|---|---|---|---|---|
| Top | 74 | 72 | 72 | none | C20, D4 |
| Bottom | 3 | 3 | 3 | none | none |

- Bottom: J1 0.0022 mm, JP1 0.0050 mm, JP2 0.0041 mm; all three rotations match under the back-side rule.
- Top: 68 of 72 within 0.006 mm at the same rotation (largest 0.00583 mm). R12 and C15 are at 0.0064 mm, same rotation. R2 is 3.1390 mm away and turned 90 (0af2117, the June reroute around ISP1); C12 is 0.3068 mm away, same rotation (e99b72a, #65).
- Interpretation: Eagle writes two decimals, so rounding alone allows up to 0.0071 mm (0.005 mm in each axis); R12 and C15 are inside that. The 0.006 mm cut is the earlier study's, not a new threshold. That study reported 72 of 75 within 0.006 mm; I count 71 (68 + 3) plus R12 and C15 at 0.0064, so every unmoved part is within rounding either way.

## BoM

### Fields (verified: ungrouped `kicad-cli sch export bom` of every field, and a grep of the four .kicad_sch files)

Placed symbols carry MF, MPN, DIGIKEY, ALT_MF, ALT_MPN and ALT_DIGIKEY, the same six as Okapi. DISP and PROD_ID appear only inside `lib_symbols` and export empty on every instance; Datasheet and Description are empty on every instance. No symbol carries `(dnp yes)`; five instances carry `(in_bom no)`. Okapi's field list serves Margay unchanged.

### Against `Production/Margay_BoM_3v0_-_2026-11-04.csv`, part by part (verified, `cmp_bom.py` in the scratch `tools/` on MF, MPN, DIGIKEY, Value and package)

81 references in the Eagle BoM, 83 in KiCad; none Eagle-only; C20 and D4 KiCad-only (KiCad additions of June 2026, per against-2023-build.md). 27 references identical. The rest:

| Refs | Change (Eagle -> KiCad) | Commit |
|---|---|---|
| J2, J3 | MPN OSTVN10A150 / OSTVN06A150 -> Phoenix 1725737 / 1725698; **MF still On Shore, DIGIKEY still ED10567-ND / ED10565-ND** | ca5edf0 (#75 #83); see finding 1 |
| J2, J3 | Package 1X10_SCREW / 1X06_SCREW -> ..._2.54_D1.1 | 20e170d (#83) |
| J3 | MF OnShore -> On Shore | c9dd88a (#82) |
| BT1 | Linx BAT-HLD-012-SMT -> MPD BK-916-TR | ecdd286, then 9edff8c (#74) |
| C2, C3 | 18 pF Murata -> 12 pF TDK CGA2B2C0G1H120J050BA | 797759b |
| XTAL1 | ECS-80-18-30-JGN-TR -> ECS-80-12-30-JGN-TR | 867945f |
| C10, C12 | 0.1 uF 0402 -> 1 uF 0603 Murata GCM188R71E105KA64D, Taiyo Yuden ALT | 25cc83d (C12, #49), 01cb15f and beec8e6 (C10), d6af397 (both to 0603, #65) |
| C13, C14 | Taiyo Yuden TMK107B7105KA-T -> Murata GCM188R71E105KA64D, old part as ALT | beec8e6 (#82) |
| C15 | 10 uF 0805 -> 4.7 uF 0603 Murata GRT188R61C475KE13J | e4a7516 (#68) |
| D1 | Diodes BAT43WS-7-F -> Vishay BAT43WS-HE3_A-08 | 388710c (#82) |
| Q2 | DMP3099L-7 -> DMP3099LQ-7, Value FDN360P -> DMP3099LQ, package SOT23-3@1 -> SOT23-3 | 70c987b (#82) |
| Q3 | Diodes 2N7002W-7-F -> onsemi 2V7002WT1G | 8e552e4 (#82) |
| U1 | Atmel ATMEGA1284P-MUR -> Microchip ATMEGA1284P-MU, Value | aec1095 (#82) |
| U3 | TPL5010DDCT -> TPL5010QDDCRQ1 | a98ab7d (#82) |
| U7 | DIGIKEY 296-50256-1-ND -> 296-TPS7A0533PDBVRCT-ND | 1e3fe38 (#82) |
| U13 | Value MAX6070AAUT18 -> MAX6070BAUT18; MF Maxim -> Analog Devices | ffa3ecd, c9dd88a (#82) |
| RTC1 | MF Maxim -> Analog Devices | c9dd88a (#82) |
| R1-R9, R11-R21, R31, R32 | Yageo -> Panasonic ERJ-2RKF, Yageo as ALT | 136a6f8 (ALT added), f145014 (swapped, #82) |
| R22, R23, R24 | Yageo / Bourns -> Susumu RG1608P-103-B-T5, Bourns ALT | 00f4534, 136a6f8, f145014 (#82) |
| R10 | 130k Yageo -> 57.6k Panasonic ERJ-3EKF5762V | ef9a4ee, then 9056e98 (#61) |
| R19 | 100k -> 10k | d76c9bb (Andy 2026-11-04; the Eagle side keeps 100k) |
| U$1 | Package VDIV_MARGAY_2021 -> VDIV_MARGAY_2026 | 910f23a (#80) |
| H1, H2 | MF/MPN '' -> N/A, DIGIKEY '' -> DNP, Value '' -> MOUNTING_HOLE4_NP_CLOSE | 5bab1ac (import) and 23a3506 (fields from the 2023 BoM), by `git log -S` |
| Q1, U6, U9, U11, U14, XTAL1, J2, J4 | Value text only (e.g. TPS79733 -> TPS797, MCP3421A1 -> MCP342, '' -> USB_C) | 5bab1ac, the Eagle-to-KiCad import, by `git log -S` |

Interpretation of the last row: Eagle's BoM Value is the user value or the device name with its technology suffix; the KiCad importer wrote a shorter name. The part numbers on these rows agree.

## DRC errors that block the build (verified, at 74eb104)

`kicad-cli pcb drc --severity-error --exit-code-violations`: exit status 5, two errors.

| Error | Footprint | Position | Footprint | Position |
|---|---|---|---|---|
| courtyards_overlap | R17 | (160.1316, 99.7586) mm | C10 | (161.2746, 102.2986) mm |
| courtyards_overlap | C10 | (161.2746, 102.2986) mm | R21 | (162.4176, 102.2986) mm |

All severities: the same two plus one warning, `track_dangling` on F.Cu, net /Power_Sensors/VBAT_SW, 0.1078 mm, at (160.0554, 101.1048) mm. Unconnected pads 0, footprint errors 0, schematic parity issues 0 (`--schematic-parity`). The board's DRC settings ignore twelve checks, among them "Footprint has no courtyard defined", "Silkscreen clipped by solder mask" and "PTH inside courtyard" (listed in the report). Both errors come from C10's move to 0603 (d6af397) and wait on Andy's layout.

## Findings, by consequence

1. **J2 and J3 would be ordered wrong.** MPN is Phoenix (1725737, 1725698) since ca5edf0, but MF still reads On Shore and DIGIKEY still reads On Shore's ED10567-ND and ED10565-ND (verified, the ungrouped export; the same Digi-Key numbers sit beside OSTVN10A150 and OSTVN06A150 in the 2026-11-04 BoM). A buyer working from DIGIKEY gets On Shore; from MPN, Phoenix. Needs Phoenix's Digi-Key numbers (not looked up here) or a decision to keep On Shore. A schematic edit, not mine to make.
2. **DRC gate closed**: two courtyard overlaps at C10 (above).
3. **The BoM lists H1, H2, JP1, JP2, JP3 and U$1 as lines** with DIGIKEY "DNP" and an empty DNP column, because none carries KiCad's DNP flag. The 2023 Eagle BoM listed them the same way. A fab reading the DNP column would not see them as unpopulated. Proposal: set DNP (or exclude from BoM) on those six in the schematic.
4. **Gerbers and job file say revision 2.2**, from the board title block (rev 2.2, date 2024-11-01). A v4.0.0-beta board would go out labeled 2.2.
5. **Job file board thickness 1.6 mm** against 1.671119 in 2023. Informational to most fabs, but it should say what is ordered.

## Questions for Andy

1. J2/J3: Phoenix (then the MF and DIGIKEY fields need Phoenix's values) or On Shore (then MPN goes back)?
2. Set DNP on H1, H2, JP1, JP2, JP3 and U$1, so the BoM's DNP column says so?
3. Title block revision and date for the beta board, and the tag format for the file names (Okapi uses `0v7`; `4v0b`, as I used in the tests, is a guess).
4. Board thickness: 1.6 mm as KiCad's stackup says?
5. Shared position script: option (a) above (canonical in NW-Tests/kicad, byte-identical copy per board), (b), or keep separate copies?
6. Keep my addition of printing the DRC report when the gate refuses (Okapi's script exits silently)?

## Proposed README paragraph (not written into `Production/README.md`)

> ### KiCad board (v3.1.0 onward)
>
> Build the fabrication files from the KiCad board with `Production/make_production.sh <tag> <date>`, for example `make_production.sh 4v0b 2026-12-10`. It writes `Margay_<tag>_<date>.zip` and `Margay_BoM_<tag>_<date>.csv` here. The script runs KiCad's design-rule check first and stops on any error, so a package is never built from a board that fails it. The zip holds nine Gerbers (copper, paste, silkscreen with the solder mask subtracted, mask, and outline), the Gerber job file, plated and non-plated Excellon drill files, and `Margay-top-pos.csv` and `Margay-bottom-pos.csv` for pick-and-place. Placement sits at the center of each part's SMD pads, as Eagle's 2023 export did, in the same coordinates as the Gerbers. Rotation on the back is KiCad's, not Eagle's: a part on the bottom reads 180 minus Eagle's angle, so the SD socket J1 reads 0 here and 180 in the 2023 files. Tell the assembler which convention the bottom file uses. Vias are covered by solder mask (tented). The BoM groups parts by value, footprint and part number, with a primary and an alternate maker and Digi-Key number where the schematic carries one.

## Sources checked

- `NW-Status/studies/margay-v4-checks/BRIEF.md`
- `Project-Okapi/Production/make_production.sh`, `Production/tools/okapi_pos.py`, `git log` of `Production/` (b82cc18, 44dad1d messages)
- `Project-Margay/Production/README.md`, `Production/tools/eagle_bom.py`, `eagle_check.py`
- `NW-Status/studies/margay-kicad/against-2023-build.md`
- `Project-Margay/Production/Margay_3v0_2023-08-01.zip` (unpacked to scratch `zip2023/`): Assembly PnP files, `drill_1_16.xln`, Gerbers, `gerber_job.gbrjob`
- `Project-Margay/Production/Margay_BoM_3v0_-_2026-11-04.csv`
- `Project-Margay/Hardware/KiCAD/*.kicad_sch`, `Margay.kicad_pcb` (read-only: kicad-cli exports, DRC, pcbnew load, grep)
- Okapi KiCad schematic fields (grep) and `Okapi_0v7_2026-11-13.zip` job file (Revision 1.0, thickness 1.6711)
- Project-Margay `git log` of the schematics and commit messages: d76c9bb, fc29ee4, ca5edf0, f145014, c9dd88a, beec8e6, 136a6f8, ef9a4ee, 9056e98, 23a3506; `git log -S` for the Value, DNP and part-number strings
- Scratch tools and outputs: `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/production-test/` (`tools/cmp_pnp.py`, `tools/cmp_bom.py`, `tools/drill_counts.py`, `probe/` DRC reports and exports, `out/`, `unz/`, `okapi-ident/`, `nosub/`)
- Not checked: Phoenix 1725737 and 1725698 Digi-Key numbers (no lookup made)
