# Check 1b: footprints and symbols for the parts v3.1 and v4 add or change

Status: COMPLETE

Library: `NW-Cold-Silicon` HEAD 27a4932 ("Library rebuilt: SC16IS752IBS added (861 footprints, 1405 symbols)"). Board: Project-Margay HEAD 74eb104. Every pad number below is printed by `pcbnew.FootprintLoad` (script `scratchpad/v4-checks/1b/scripts/pads.py`), and every symbol pin by `sympins.py` reading `nw-cold-silicon.kicad_sym`. Pad sizes are given as the copper extent in the footprint's own axes (x by y), after the pad's rotation.

## Parts table

One row per new or substituted part the issues name. "Library footprint" is the nw-cold-silicon footprint that matches or would be used; "–" is none. Verdicts: **match** (pad for pad and pin for pin against the maker's land, F-number gives the numbers), **close** (usable, not the maker's current land), **none** (nothing suitable in the library), **1a** (the footprint is already on the board under another reference and is check 1a's), **open** (the issue has not chosen a part).

| Issue | Part | MPN | Package | Library footprint | Footprint verdict | Library symbol | Differences |
|---|---|---|---|---|---|---|---|
| #66 | U_A, U_B ideal diodes | LM66100QDCKRQ1 (alt LM66100DCKR) | SC-70-6 (DCK0006A) | `DCK_R-PDSO-G6` | match | none | no courtyard (F1) |
| #66 | U_SS soft-start switch | TPS22917DBVR | SOT-23-6 (DBV0006A) | `DBV0006A` | match | `TPS22917DBV`, pins match | symbol names `DBV_R-PDSO-G6` (older land) and MPN TPS22917DBVT (F2) |
| #66 | C_CT | GCM155R71C104KA55D | 0402 | `C0402` | 1a | – | existing line |
| #66 | VSYS bulk x2 | GRM31CR61A107MEA8L | 1206 | `C1206` / `C3216` (or KiCad `C_1206_3216Metric`) | open | – | Okapi's C43 sits on `C1206_TANT`; Murata land not retrieved (F5) |
| #66 | C6 | 4.7 µF 0603, part number not given | 0603 | `C0603` | 1a | – | which 4.7 µF part is open (F10) |
| #66 | R_PU, two CE resistors | ERJ-2RKF1002X (10 kΩ line) | 0402 | `R0402` | 1a | – | existing line |
| #70 | Series Schottky | BAT43WS-HE3_A-08 | SOD-323 | `SOD323-R` | 1a | – | D1/D4's line |
| #70 | Series resistor | 1 kΩ, part number not given | – | – | open | – | no 1 kΩ line on Margay (F10) |
| #70 | VBAT bulk | GRM31CR61A107MEA8L | 1206 | as #66 | open | – | F5 |
| #71 | R_EN, C_EN | 10 kΩ and 0.1 µF lines | 0402 | `R0402`, `C0402` | 1a | – | existing lines |
| #73 | EN pull-down | 100 kΩ or 1 MΩ, not chosen | – | – | open | – | value and part open (F10) |
| #72, #55 | Clamp arrays x5 | TPD4E1U06DBVR | SOT-23-6 (DBV0006A) | `DBV0006A` | match | none | no courtyard (F3) |
| #72, #55 | Clamp second source | USBLC6-4SC6 / -4SC6Y | SOT23-6L | `DBV0006A` | match (fits) | none | ST's own land: pads 0.6 x 1.2, rows 2.3; leads land inside TI's pads (F3) |
| #72, #55 | VBAT+ TVS | TVS0500DRVR | WSON-6 2x2 (DRV0006A) | `DRV0006A` | match | none | center pad named EP; no courtyard (F4) |
| #72 | Series resistors x6 | ERJ-2RKF3300X | 0402 | `R0402` | 1a | – | existing line |
| #72 (proposal) | H1 earth lug | plated 4-40 hole | – | `4_40_GND` / `4_40_PLATED` | close | – | drill 3.175 against H1's 2.946; descr says non-plated (F7) |
| #48 | RTC_INT pull-up | RC0402FR-0710KL in the issue; Margay's 10 kΩ line is ERJ-2RKF1002X | 0402 | `R0402` | 1a | – | issue and board name different 10 kΩ parts |
| #52 | U14 bypass | 0.1 µF line | 0402 | `C0402` | 1a | – | issue body names other parts (F10) |
| #53 | J1 bypass pair | 0.1 µF line and 4.7 µF 0603 | 0402, 0603 | `C0402`, `C0603` | 1a | – | F10 |
| #51 | AREF capacitor | GCM155R71C104KA55D | 0402 | `C0402` | 1a | – | AVCC filter open |
| #67 | C5 moves | GCM155R71C104KA55D | 0402 | `C0402` | 1a | – | no new part |
| #68 | C15 | GRT188R61C475KE13J (alt EMK107ABJ475KA-T) | 0603 | `C0603` | 1a | – | board still has the 0805 land (pcbnew) |
| #77 | BT1 holder | BK-916-TR | MPD BK-916 | `MPD_BK-916` | match (every given dimension) | BATTERY_COIN12MM (pad names GND, POWER0 match) | tab-pair spacing not dimensioned by MPD (F6) |
| #75, #83 | J2, J3 terminals | Phoenix 1725737, 1725698 (On Shore OSTVN alternate) | 2.54 mm, 10 and 6 positions | `1X10_SCREW_2.54_D1.1`, `1X06_SCREW_2.54_D1.1` | 1a | – | on the board since v3.1 |
| #76 (fallback) | USB bridge | CP2102N-A02-GQFN24 | QFN-24 4x4 | `QFN24` | close | none (KiCad has one) | center pad 2.6 against 2.55, no paste on it, named EP (F8) |
| #76 (fallback) | USB bridge | FT234XD-R | DFN-12 3x3 | `DFN_12_3X3` | close | none (KiCad has one) | center pad 2.38 under D2 min 2.40; FTDI gives no land (F8) |
| #76 (fallback) | Ioff buffer | SN74LVC1G125DCKR | SC-70-5 | `DCK_R-PDSO-G5` | 1a | `SN74LVC1G125SC70` | symbol pins not checked against TI (F8) |
| #40 (option) | Dual SPDT | TS5A23157DGSR | VSSOP-10 (DGS0010A) | `VSSOP_10` | match | none | no courtyard (F9) |
| #50, #51, #57, #66 alt | ferrite, AVCC filter, SHT4x, TPS2116 | not chosen | – | – | open | – | not checked (F10) |

## Findings ranked by consequence

1. **No library symbol exists for the LM66100, TPD4E1U06 (or USBLC6-4), TVS0500 or TS5A23157.** The footprints are ready; the symbols are not. Each must be written from the pin tables in F1, F3, F4 and F9. Two traps to carry into them: (a) the TVS0500's ground includes the exposed pad, which `DRV0006A` names EP, so a symbol without an EP pin leaves the center pad on no net; (b) one clamp symbol serves both the TI and ST parts only if pin 5 is drawn as NC/VBUS and left open on J2/J3 (F3).
2. **The 100 µF 1206 has no settled land, and Okapi's copy of the same part sits on a tantalum footprint** (`C1206_TANT`: 1.19 mm wide pads named + and -). Copying Okapi's C43 into Margay's three new positions would carry that land. Murata's land table for GRM31 could not be fetched (F5).
3. **The library's `TPS22917DBV` symbol names `DBV_R-PDSO-G6`, an older TI land** (rows 2.7, pads 1.05 long) rather than `DBV0006A`, which matches the current DBV0006A exactly, and its MPN field is the DBVT reel (F2). Workable either way; the build rule should pick `DBV0006A` and TPS22917DBVR.
4. **Every new-part footprint that matches (DCK_R-PDSO-G6, DBV0006A, DRV0006A, VSSOP_10, QFN24, DFN_12_3X3) has no courtyard.** DRC will not report a courtyard overlap for any of them in the v4 layout. The library adds courtyards only by an explicit build rule (`tools/build.py`, `COURTYARD`, one entry today).
5. **Parts named without a part number, or with two:** the 1 kΩ in #70, the EN pull-down in #73 (value open), the 4.7 µF 0603 (two Murata parts named), and #48's 10 kΩ (the issue's Yageo against the board's Panasonic line) (F10).
6. **H1 as an earth lug** would use a library footprint with a 3.175 mm drill against today's 2.946 mm and a descr that says "Non-Plated" (F7).
7. Fallback parts only: the CP2102N and FT234XD footprints are close, not exact (F8).

## Open questions for Andy

1. The 100 µF 1206 land: `C1206` (gap 1.2 mm) or KiCad's IPC `C_1206_3216Metric` (gap 1.8 mm), and should Okapi's C43 move off `C1206_TANT` as well? Murata's table would decide it; a copy from Murata's site or Digi-Key's spec link is needed.
2. #70's 1 kΩ: which part (an 0402 to match the resistor lines is a proposal)?
3. #73's EN pull-down: 100 kΩ or 1 MΩ, and which part?
4. The 4.7 µF 0603 for C6 and #53: GRT188R61C475KE13J (C15's) or GRM188Z71C475KE21D (#68's first proposal)?
5. #48's pull-up: the board's 10 kΩ line (ERJ-2RKF1002X) rather than the issue's RC0402FR-0710KL? (The board's line is the obvious choice; stated so it is decided rather than assumed.)
6. H1 as an earth lug: plate it at all, and if so at 2.946 mm (a new footprint) or the library's 3.175 mm?
7. Courtyards for the new footprints: add them as build rules in nw-cold-silicon before the v4 layout, so DRC checks placement?
8. #40: switch SCL in v4 (TS5A23157DGSR or a second SN74LVC1G3157), or leave it shared?

## Findings log (appended as confirmed)

### F1. LM66100 (#66, U_A and U_B): footprint `DCK_R-PDSO-G6` matches TI's land pattern exactly; no symbol

- **verified**, TI SLVSEZ8A (LM66100, March 2019, revised June 2019) and SLVSGD6A (LM66100-Q1, November 2021, revised March 2022), both "Pin Functions" (p3) and package drawing DCK0006A (4214835/D 11/2024), "Example board layout": 6X (0.9) pad length, 6X (0.4) pad width, 4X (0.65) pitch, (2.2) row spacing center to center. Both datasheets carry the same drawing number.
- Pin table, both datasheets: 1 VIN, 2 GND, 3 CE, 4 N/C ("can be tied to GND or left floating"), 5 ST, 6 VOUT.
- `nw-cold-silicon:DCK_R-PDSO-G6` (already U4's footprint, SN74LVC1G3157DCKR): pads 1-3 at y = +1.1, x = -0.65 / 0 / +0.65; pads 4-6 at y = -1.1, x = +0.65 / 0 / -0.65; each 0.4 x 0.9 mm. Row spacing 2.2, pitch 0.65, pad 0.4 x 0.9: **identical to DCK0006A**. Numbering runs counterclockwise from pin 1 seen from the top, as the SC-70 standard does.
- No courtyard (F.CrtYd empty); descr empty. The other SC-70-6 footprints in the library differ from TI's land: `SC-70_6` (0.47 x 1.0, rows 1.8), `SC70-6L` (0.35 x 0.8, rows 1.7), `SOT-363` (0.3 x 0.7, rows 1.6).
- **No LM66100 symbol** in `nw-cold-silicon.kicad_sym` (grep for "LM66100" in symbol names: 0). A symbol is needed, with the six pins above.

### F2. TPS22917DBVR (#66, U_SS): `DBV0006A` matches TI's land exactly; the library symbol points at an older DBV footprint and the -DBVT reel

- **verified**, TI SLVSDW8B (September 2017, revised December 2021), Table 6-1 Pin Functions: 1 VIN, 2 GND, 3 ON, 4 CT, 5 QOD, 6 VOUT. Package DBV0006A (4214840/G 08/2024), land pattern example: 6X (1.1) pad length, 6X (0.6) width, 2X (0.95) pitch, (2.6) row spacing.
- `nw-cold-silicon:DBV0006A` (descr "SOT-23-6 Alternate\nRef datasheet"): pads 1-3 at x = -1.3, y = -0.95 / 0 / +0.95; pads 4-6 at x = +1.3, y = +0.95 / 0 / -0.95; each 1.1 x 0.6. **Identical to TI's DBV0006A land.** Numbering counterclockwise from pin 1 at the top left.
- `nw-cold-silicon:DBV_R-PDSO-G6`, the footprint the library's `TPS22917DBV` symbol names: pads 0.6 x 1.05 on rows 2.7 apart (pads 1-3 at y = +1.35). Against TI's current land: 0.05 mm shorter pads, row spacing 0.1 mm wider, toe 1.875 against 1.85 mm from center, heel 0.825 against 0.75 mm. It is an older TI land, workable, not the current one.
- Library symbol `TPS22917DBV`: pins 1 VIN, 2 GND, 3 ON, 4 CT, 5 QOD, 6 VOUT, **matching Table 6-1**. Fields: MPN `TPS22917DBVT` (the 250-piece reel) with DIGIKEY 296-48370-1-ND, where #66 names TPS22917DBVR. QOD is typed power_in: #66 leaves QOD open, so the schematic needs a no-connect flag on it (an ERC matter, not a fault).

### F3. TPD4E1U06DBVR (#72, #55; five arrays) and its second source USBLC6-4SC6: both fit `DBV0006A`; no symbol for either

- **verified**, TI SLVSBQ9E (December 2012, revised October 2026), Figure 4-2 (DBV top view) and Table 4-1: 1 D1+, 2 GND, 3 D2+, 4 D2-, 5 NC ("Can be left floating, grounded, or connected to VCC"), 6 D1-. Orderable TPD4E1U06DBVR: SOT-23 (DBV), 6 pins. Package DBV0006A, the same drawing as the TPS22917 (4214840/G 08/2024): land 6X (1.1) x 6X (0.6), pitch 0.95, rows (2.6). Lead tip to tip 2.6–3.0, foot 0.3–0.6, lead width 0.25–0.50.
- `nw-cold-silicon:DBV0006A` is **identical to that land** (F2).
- **verified**, ST USBLC6-4 datasheet DocID11068 Rev 7 (November 2015), Figure 1: 1 I/O1, 2 GND, 3 I/O2, 4 I/O3, 5 VBUS, 6 I/O4. Pin for pin onto the TPD4E1U06: I/O on 1, 3, 4, 6, GND on 2, and pin 5 (VBUS on ST, NC on TI). Table 3 (SOT23-6L): H 2.60–3.00, L 0.10–0.60, b 0.35–0.50, e 0.95, the same lead envelope as TI's DBV0006A. ST's own footprint (Figure 20): pads 0.60 x 1.20, pitch 0.95, 3.50 outer and 1.10 inner, so rows 2.30 apart center to center. On `DBV0006A` the ST part's leads (tip at most 1.50 mm from center, heel at least 0.70 mm) land inside TI's pads (0.75 to 1.85 mm): computed from the two tables. The ESD report's "same pads" claim holds.
- TI also sells the TPD4E1U06 in DCK (SC-70, TPD4E1U06DCKR, active per the orderable table), whose pins are the same; it would sit on `DCK_R-PDSO-G6` (F1). Recorded as a fact, not a proposal.
- **No symbol** for TPD4E1U06, USBLC6-4 or SP0503 in `nw-cold-silicon.kicad_sym` (grep: 0 each).
- The ESD report's rule that pin 5 is left unconnected on the J2/J3 arrays and tied to VBUS at J4 must be carried by the symbol: one symbol with pin 5 named NC/VBUS serves both parts.

### F4. TVS0500DRVR (#72, #55; VBAT+): `nw-cold-silicon:DRV0006A` matches TI's land exactly; no TVS0500 symbol

*(Corrected in place, 2026-12-10: this finding first said no library footprint matched. A search by name with a truncated listing missed `DRV0006A`; the full descr index (`fpindex.tsv`) found it. The superseded comparison is kept below.)*

- `nw-cold-silicon:DRV0006A` (descr "WSON 6 pin, 2x2mm DRV0006A", used by the library's `TPS61099DRV` symbol): pins 1-3 at x = -0.975, y = -0.65 / 0 / +0.65, pins 4-6 at x = +0.975, y = +0.65 / 0 / -0.65, each 0.45 x 0.30; center pad 1.0 x 1.6 named **EP**, with paste as two F.Paste polygons of 1.0 x 0.7 separated by 0.2 (1.40 of 1.60 mm², 87.5 %). Against TI's land below: pads 0.45 x 0.30, rows 1.95, pitch 0.65, center pad 1 x 1.6 and 88 % paste coverage. **Identical.** Numbering counterclockwise from pin 1 at the top left. No courtyard.
- The TVS0500's GND is pins 1-3 and the exposed pad: a TVS0500 symbol needs a pin numbered EP (or the build rule renames the pad), or the center pad joins no net.

Superseded first reading:

- **verified**, TI SLVSED2C (December 2017, revised November 2019), Pin Functions: IN on 4, 5, 6; GND on 1, 2, 3 and the exposed thermal pad. Package DRV0006A (4222173/D 09/2026): body 1.9–2.1 x 1.9–2.1, pitch 0.65, lead width 0.25–0.35, lead length 0.2–0.3, exposed pad 1 ± 0.1 x 1.6 ± 0.1 (read from the text extraction of the outline, where "2X 1.3" is the span of the outer pins). Note 3: "The package thermal pad must be soldered to the printed circuit board."
- TI land pattern example: pin pads 6X (0.45) x 6X (0.3), pitch 4X (0.65), pad rows (1.95) apart center to center, exposed pad (1) x (1.6), optional vias (0.2). Stencil: pin openings as the pads; exposed pad printed at 88 % coverage by area (the opening dimensions read (0.45), (0.7) and (1) in the text extraction; their exact arrangement is UNVERIFIED without the figure).
- Library candidates other than `DRV0006A`, none a match:
  - `DFN_6_2X2` ("DFN, 6 pin, 2x2mm, 0.65mm Pitch, Thin, MT"): pins 0.26 x 0.40 on rows 1.8 apart, exposed pad 1.3 x 0.8, plus a 0.254 mm drilled via in the pad. Exposed pad 0.2 mm short in one axis and 0.3 mm short in the other.
  - `UTDFN6`: pins 0.48 x 0.36 on rows 1.85 apart, exposed pad 0.71 x 1.4, pads named P$1–P$7 (would need renumbering).
  - `DSE_S-PWSON-N6`: a 1.5 x 1.5 mm part without exposed pad. Not a candidate.
- KiCad standard `Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm` (descr cites TI's TPS61040 DRV): exposed pad 1.0 x 1.6 (matches), paste split in two 0.81 x 0.64 openings; pin pads 0.375 x 0.40 on rows 1.775 apart, against TI's 0.45 x 0.30 on 1.95. Its pins are 0.1 mm wider (gap 0.25 against 0.35 mm) and reach 0.0875 mm less far out. Close, not TI's current land; courtyard 2.75 x 2.59.
- **No TVS0500 symbol** in the library.
- Fallback ESDA7P60-1U1M (ST, 1610 UDFN, named in the ESD report): different pads, not checked here.

### F5. 100 µF 1206, GRM31CR61A107MEA8L (#66 x2 on VSYS, #70 x1 at VBAT): the library's 1206 capacitor lands differ from the IPC land, and Okapi carries this part on a tantalum land; Murata's land not retrieved

- The part is new to Margay. Okapi carries it as C43 on **`nw-cold-silicon:C1206_TANT`** (**verified**, `Project-Okapi/Hardware/KiCAD-10import/Core_Supply.kicad_sch`).
- Library 1206 lands (pcbnew):
  - `C1206` ("CAPACITOR"), `C3216` ("CAPACITOR") and `1206` ("Generic 3216 (1206) package"): pads 1.6 x 1.8 at x = ±1.4; gap 1.2, extent 4.4, width 1.8.
  - `C1206K` ("KEMET 1206 reflow"): pads 1.5 x 2.0 at ±1.5; gap 1.5, extent 4.5, width 2.0; no courtyard.
  - `C1206_TANT`: pads named **+ and -**, 1.06 x 1.19 at ±1.355; gap 1.65, extent 3.77, **width 1.19**.
- KiCad standard `Capacitor_SMD:C_1206_3216Metric` (IPC-7351 nominal): pads 1.15 x 1.8 at ±1.475; gap 1.8, extent 4.1, width 1.8.
- Murata's recommended land for GRM31 was not retrieved: `search.murata.co.jp/.../GRM31CR61A107MEA8-01.pdf` returned 404, `murata.com/.../productdetail` redirects to `pim.murata.com`, which renders by script (WebFetch saw an empty page). The chip's width (1.6 mm nominal for a 3216 body) is from memory, UNVERIFIED.
- What it means (interpretation): `C1206_TANT` is a land for a molded tantalum, 1.19 mm wide under a ceramic body of about 1.6 mm, with polarity pad names that a ceramic does not need. Copying Okapi's C43 footprint to Margay would carry both. `C1206` or the KiCad IPC land is the conventional choice; which, and whether `C1206`'s 1.2 mm gap suits Murata's terminations, needs Murata's land table.

### F6. BT1, MPD BK-916-TR on `MPD_BK-916` (#77): every dimension the drawing gives is in the footprint; the tab-pair spacing is the footprint author's

- **verified**, MPD drawing BK-916 rev E (10/24/18), "PCB LAYOUT" (rendered and read): 17.8 [0.70] overall, four 2.5 x 2.5 [0.10] pads ("4 pls"), negative contact pad Ø10.2 [0.40] "nickel or gold plated". Body 15.60 tab to tab, 13.80 x 9.60. The pad-to-pad spacing within each end pair is **not dimensioned**, and the drawing gives no offset between the tab pairs and the cell center (both already stated in the footprint's descr).
- `nw-cold-silicon:MPD_BK-916`: GND Ø10.2 round at (0, 0), no paste; four pads POWER0, 2.5 x 2.5 at x = ±7.65, y = ±1.5. 17.8 / 2 - 2.5 / 2 = 7.65, so the overall span matches; pairs 3.0 mm apart center to center (0.5 mm gap), courtyard 18.39 x 13.09.
- Tabs reach x = ±7.80 (15.60 / 2) and are 0.9 long (drawing), so each tab foot lies at 6.9–7.8 mm from center, inside the pad's 6.40–8.90 mm: computed.
- Pad names GND and POWER0 are those of the present `LINX_BAT-HLD-012-SMT` (pcbnew), so the symbol on BT1 needs no change for the swap. The schematic's BT1 still names `LINX_BAT-HLD-012-SMT` (kicad-cli BoM export), as #77 expects.
- Unsettled, as in #77: the tab pair's position across y. The drawing's side view gives 2.1 from the body's top edge and 2.0 / 1.0 for the tab features, without a datum on the cell center.

### F7. H1 as a plated earth lug (ESD report proposal, #72): the library has a plated 4-40 footprint, with a larger drill than H1 and a wrong descr

- `4_40_CLOSE` (H1, H2 today): NPTH, drill 2.9464, courtyard 6.96 x 6.97.
- `4_40_GND`: plated, pad named GND, **drill 3.175**, pad 4.191 (0.508 mm ring), **no courtyard**, descr says "4x40 **Non-Plated** Mounting Hole". `4_40_PLATED`: the same copper with pad P$1 and a courtyard 4.90 x 4.90, the same wrong descr.
- What it means (interpretation): plating H1 with the library part changes the drill from 2.946 to 3.175 mm and drops the keepout ring the CLOSE variant draws. A 2.946 mm plated variant would keep today's fit; a proposal.

### F8. FT231X replacement candidates (#76; not planned for v4): the library has no exact land for either; prior studies already compared KiCad's

- Decision on #76 (Andy, 2026-11-12): the FT231X stays on v4 unless supply forces a change. Checked anyway, since the brief names them.
- **CP2102N-A02-GQFN24**, **verified** Silicon Labs CP2102N datasheet Rev. 1.5, Table 7.2: C1 = C2 = 3.90, E 0.50, X1 0.30, Y1 0.85, X2 = Y2 2.55; paste for the center pad as a 2 x 2 array of 0.9 mm squares on 1.2 mm pitch (from the 2026-11-11 study; Note 7 not re-read here). `nw-cold-silicon:QFN24` ("24 pin QFN package, 4x4 mm size, 0.5mm pitch"): pads 0.30 x 0.85 on ±1.95 (C = 3.90), pitch 0.5, numbering counterclockwise from pin 1 at the top of the left side; center pad 2.6 x 2.6 (0.05 over X2), **no paste on the center pad**, pad named EP (the CP2102N's pin 25 is GND), no courtyard. With paste openings added and the pad renamed 25, it would be Table 7.2 within 0.05 mm. KiCad's `QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm` was compared in `sourcing-brands/2026-11-11-cp2102n-replacement-study-agent-report.md` (pads 0.25 wide, center pad 2.6). No CP2102N symbol in nw-cold-silicon; KiCad's `Interface_USB:CP2102N-Axx-xQFN24` matches Table 5.2 per that study.
- **FT234XD** (FT_000753 v1.6, Fig. 9.1 as read by the 2026-11-11 study): 3.00 x 3.00, e 0.45, b 0.18–0.28, L 0.30–0.50, center pad E2 1.50–1.65 by D2 2.40–2.55; FTDI gives no land. `nw-cold-silicon:DFN_12_3X3`: pads 0.25 x 0.7 on rows ±1.4, pitch 0.45, counterclockwise from pin 1; center pad 2.38 x 1.65, **0.02 mm under D2 minimum**, named EP, no paste on it, no courtyard. No FT234XD symbol in nw-cold-silicon (KiCad's `Interface_USB:FT234XD` exists).
- **SN74LVC1G125DCKR** (the Ioff buffer the CP2102N path needs): library symbol `SN74LVC1G125SC70` has pins 1 ~OE, 2 A, 3 GND, 4 Y, 5 VCC, footprint `DCK_R-PDSO-G5`, MPN field 74LVC1G125DCKRG4. Not checked against TI's datasheet (not downloaded): UNVERIFIED.

### F9. TS5A23157DGSR (#40, a dual SPDT to switch SCL as well; part UNVERIFIED in the issue): `VSSOP_10` matches TI's land exactly; no symbol

- **verified**, TI SCDS165F (May 2004, revised January 2019): orderable TS5A23157DGSR, VSSOP (DGS), 10 pins (also RSE, UQFN-10). Pin Functions (DGS): 1 IN1, 2 NO1, 3 GND, 4 NO2, 5 IN2, 6 COM2, 7 NC2, 8 V+, 9 NC1, 10 COM1. DGS0010A land: 10X (1.45) x 10X (0.3), 8X (0.5) pitch, rows (4.4).
- `nw-cold-silicon:VSSOP_10`: pads 0.3 x 1.45 on rows y = ±2.2 (4.4), pitch 0.5, pin 1 bottom left, counterclockwise. **Identical.** No courtyard, empty descr. `MSOP_10` ("MSOP, 3x3mm, 0.5mm pitch"): pads 1.4 x 0.3, rows 4.4, a close second.
- No TS5A23157 symbol. #40 itself remains a choice between this, a second SN74LVC1G3157 (U4's part and footprint, checked in 1a) and leaving SCL shared.

### F10. Passive lines the issues add, and parts named without a part number

- On existing board lines (these footprints are on the board today and belong to check 1a; not repeated here): 10 kΩ 0402 ERJ-2RKF1002X on `R0402` (#48 pull-up; #66 R_PU and two CE resistors; #71 R_EN); 0.1 µF 0402 GCM155R71C104KA55D on `C0402` (#66 C_CT, #71 C_EN, #52 at U14, #53 at J1, #51 at AREF; #67 moves C5, no new part); 330 Ω 0402 ERJ-2RKF3300X on `R0402` (#72, six); 4.7 µF 0603 on `C0603` (#53; #66's C6 at 4.7 µF; #68's C15); BAT43WS-HE3_A-08 on `SOD323-R` (#70, D1/D4's line).
- **Two different 4.7 µF 0603 parts are named.** #68's body proposes Murata GRM188Z71C475KE21D, "the line Okapi already uses and #66 brings to C6"; #68's closing comment and the schematic's C15 (kicad-cli BoM) are Murata GRT188R61C475KE13J. #66 gives C6 a value (4.7 µF) and no part number. Which part C6 and #53's capacitor take is open.
- **Named without a part number:** the 1 kΩ in series with the coin cell (#70; Margay has no 1 kΩ line, kicad-cli BoM), and the EN pull-down (#73, 100 kΩ or 1 MΩ, value open; Margay has no 100 kΩ or 1 MΩ line).
- **The issue text names parts that do not match their own descriptions** (bodies written before the 2026-11 reviews): #52 and #53 give GRM155R71A104KA01D, described there as 100 nF, 100 V, X5R; #53 offers GRM155R60J106ME47D 10 µF 0402 and #51 a 10 µF 0402 and ferrite BLM15AG601SN1D. The later comments replace the capacitors with Margay's own lines (#53: 0.1 µF plus the 4.7 µF 0603; #51: AREF 100 nF GCM155R71C104KA55D). The suffix decoding (voltage, dielectric) is from memory, UNVERIFIED; the point is that the bodies are not the plan.
- Not part choices yet, so not checked: #51's AVCC filter (open for v4), #50's options (ferrite or 10 Ω; #66 open item 2 instead moves 3V3OUT off the rail), #57's SHT40/SHT45 suggestion and 1 MΩ SDO pull-down (the library has `SHT4X` and SHT4x symbols, unchecked), #66's TPS2116 alternative ("unchecked" in the issue), the ESD fallback ESDA7P60-1U1M, and #72's superseded SP0503BAHTG (SOT-143; `SOT143B` exists, unchecked).
- No new parts: #56, #57 (placement), #59 (placement; the v3.1 crystal and 12 pF caps are on the board, 1a), #61 (R10 is on the board, 1a), #85, #29, #9, #69, #37.

## Sources checked

- Project-Margay issues, read in full with `gh issue view N --json title,body,comments` (`gh issue view --comments` returned empty for #29, #37, #50, #77, #85; the JSON form worked): v4.0.0 open #85, #76, #75, #73, #72, #71, #70, #66, #59, #57, #56, #55, #53, #52, #51, #50, #48, #40, #29, #9; v3.1.0 open #77, #69, #68, #67, #61, #37; closed in v3.1.0 #83, #82, #81, #80, #79, #78, #74, #65, #63, #62, #58, #54, #49, #45, #43, #42, #41; closed in v4.0.0 #39, #38; also #84. Copies in `scratchpad/v4-checks/1b/issues/`.
- Studies: `okapi-hardware-audit/sources/2026-11-12-margay-v4-esd-agent-report.md`, `margay-v4-board-size.md`, `DECISIONS.md` (Margay lines), `margay-rtc-cold.md` (grep for the 1 kΩ), `sources/2026-11-08-dual-0402-0603-land-agent-report.md` (headings only); `sourcing-brands/2026-11-11-cp2102n-replacement-study-agent-report.md` and `2026-11-11-ft234xd-replacement-study-agent-report.md` (footprint sections).
- Datasheets, all already in `scratchpad/v4-checks/datasheets/` (downloaded by sibling checks) or `NW-Status/studies/sourcing-brands/`: TI SLVSEZ8A (LM66100), SLVSGD6A (LM66100-Q1), SLVSDW8B (TPS22917), SLVSBQ9E (TPD4E1U06), SLVSED2C (TVS0500), SCDS165F (TS5A23157); ST DocID11068 Rev 7 (USBLC6-4, `3b-usblc6-4.pdf`); Silicon Labs CP2102N Rev. 1.5; FTDI FT234XD v1.6 (via the 2026-11-11 study); MPD BK-916 rev E (rendered).
- Dead ends: Murata GRM31CR61A107MEA8 spec `https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM31CR61A107MEA8-01.pdf` (404 HTML), `https://www.murata.com/en-us/products/productdata/8796743352350/GRM31CR61A107MEA8-01.pdf` (HTML), Murata catalog `c02e.ashx` (HTML), `https://pim.murata.com/en-us/pim/details/?partNum=GRM31CR61A107MEA8%23` (script-rendered, empty to WebFetch). TI SN74LVC1G125 datasheet: not downloaded.
- Library: NW-Cold-Silicon 27a4932, `nw-cold-silicon.pretty` (pads via `scratchpad/v4-checks/1b/scripts/pads.py`; descr index `fpindex.tsv`, all 861 footprints, re-searched after it finished with no match beyond those reported; full grep of the `.kicad_mod` files by package patterns), `nw-cold-silicon.kicad_sym` (`sympins.py`), `tools/build.py` (courtyard rule), `PROVENANCE.md`.
- KiCad 10 standard library: `Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm`, `Capacitor_SMD:C_1206_3216Metric`.
- Board and schematic: `kicad-cli sch export bom` of `Margay.kicad_sch` (v3.1 at 74eb104) and `pcbnew.LoadBoard` of `Margay.kicad_pcb` (footprints of J2, J3, BT1, C5, C6, C10, C12, C15, R10, XTAL1, H1, H2). Okapi: `Project-Okapi/Hardware/KiCAD-10import/Core_Supply.kicad_sch` (C43).
