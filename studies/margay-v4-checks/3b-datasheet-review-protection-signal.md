# Check 3b: datasheet review of protection, signal, sourcing and mechanical changes

Status: COMPLETE

Agent 3b, 2026-12-10. Issues (Project-Margay): #72, #55, #56, #52, #53, #40, #59, #57, #76, #75, #85, #29, #67, #68, #77. Schematic: Project-Margay HEAD 74eb104, netlist exported with kicad-cli from a copy (scratchpad `3b/net.xml`, per-net dump `3b/nets.txt`). Power-path and clock (RTC) issues are left to the other agent; #59 (the main crystal) is covered here because the brief names the crystal's load capacitance.

How to read this: each claim is tagged **verified** (with the document, revision and page, or the netlist) or **from memory** / **UNVERIFIED**. "PDF p." is the page of the PDF file; where the document prints its own page number, that is given instead. Interpretation is set apart under **Reading:** and is mine, not the datasheet's. A threshold or value I chose is marked PROPOSAL.

## Common facts used by several sections

Netlist facts (verified, `3b/nets.txt`):
- `AX`: J3.5, R24.2, U14.1 (MCP3421 VIN+). U14.6 (VIN−) is on GND: the ADC is used single-ended.
- `VREF`: J3.6, C18 (0.1 µF), U13.5/.6 (MAX6070 OUTS/OUTF), U1.34 (ATmega PA3/ADC3), direct.
- `VSWITCH`: J3.2, U11.1 (MIC94090 VOUT) only. No capacitor on the net.
- `VBAT+`: J3.4, C12 (1 µF, GCM188R71E105KA64D), Q1.1 (gate), U6.4 (TPS79733 VIN), U8.A2 (TPS22916 VIN).
- `3V3_AUX`: C15 (4.7 µF, GRT188R61C475KE13J), C16 (0.1 µF), J1.4, J2.2, J2.8, RTC1, U12 (BME280 VDD, VDDIO, CSB and SDO), U13, U14, U4, U5, U7.5 (TPS7A05 OUT).
- `SCL`: J2.10, R16 (10 kΩ to 3V3_AUX), RTC1.8, U1.19, U12.4, U14.3. `SDA`: R15 (10 kΩ to 3V3_AUX), U1.20, U4.4 (A). `SDA_OB`: U4.3 (B1), JP1.1, RTC1, U12, U14. `SDA_EXT`: J2.9, JP1.2, U4.1 (B2). No pull-up sits on `SDA_EXT` or `SDA_OB`; R15 pulls whichever segment U4 selects.
- `D+`/`D−`: J4, C8/C7 (12 pF, CGA2B2C0G1H120J050BA, to GND) and R4/R3 (27 Ω) to U2 (FT231X). The 12 pF capacitors are on the connector side of the 27 Ω.
- TX_EXT (U1.12), RX_EXT (U1.11), ADC_EXT_A0 (U1.37), GPIO_EXT_D0 (U1.43): J2 to the ATmega, direct.

Absolute maxima of the pins the clamps protect (verified):

| Pin | Part | Absolute maximum | Source |
|---|---|---|---|
| Any I/O except RESET | ATmega1284P | −0.5 V to VCC + 0.5 V; 40 mA DC per pin | DS40002070B, §28, p. 326 |
| USBDP, USBDM | FT231X | −0.5 to +3.63 V; HBM 2 kV | FT_000565 v1.6, Table 5.1, p. 14 |
| VIN+ (and all pins) | MCP3421 | VSS − 0.3 to VDD + 0.3 V; ≥ 6 kV HBM | DS22003E, §1.1 p. 2 and §4.5.2 p. 12 |
| IN | TPS7A05 | −0.3 to 6.0 V; OUT VIN + 0.3 or 3.6 V, whichever is smaller; HBM ±1000 V | SBVS254D, §6.1 |
| VIN | TPS79733 | −0.3 to 6 V; HBM ±2000 V; TJ −40 to 85 °C | SLVS332J, abs max |
| VIN | TPS22916 | −0.3 to 6 V; HBM ±2000 V | SLVSDO5F, §6.1 p. 4 |
| IN1, IN2 | TPS2104 | −0.3 to 6 V; HBM 2 kV | SLVS235A, abs max |
| Gate–source | DMG3404L (Q1) | ±20 V; VDSS 30 V | DS31787 Rev. 9-2, p. 2 |
| VIN | MIC94090 (U11) | 6 V | web-search summary of Microchip DS20006706B, not read directly (UNVERIFIED) |
| OUTF/OUTS | MAX6070 (U13) | not checked: the datasheet did not download (dead end) | – |

The clamp (verified, TI TPD4E1U06 SLVSBQ9E, Oct 2026, p. 4–6): VRWM 5.5 V; VBR 6.5 min / 8.5 max V at 1 mA; VCLAMP 11 V at 1 A and 15 V at 3 A (8/20 µs); CL 0.8 typ / 1 max pF at 2.5 V; ILEAK 1 typ / 10 max nA at 2.5 V; IEC 61000-4-2 ±15 kV contact; −40 to 125 °C. The Electrical Characteristics table (§5.6, p. 5) is headed "over recommended operating free-air temperature range (unless otherwise noted)" and the ILEAK row carries no temperature note, so on the datasheet's own wording the 10 nA maximum holds from −40 to 125 °C (the 2026-11-12 report read it as a 25 °C figure; this is the better reading). Figure 5-6 (typical ILEAK at 2.5 V) is near 0 pA below 25 °C and about 50 pA at 85 °C. Figure 5-3 (8 kV contact, p. 6): a spike of about 150 V for under 1 ns, about 30 V at 20 ns, then 15–20 V out to 200 ns (read off the plot, approximate).

Charge of one IEC 61000-4-2 discharge (from memory: 150 pF, 330 Ω network; the 330 Ω is confirmed by ST DocID11068 Rev 7 §2.1 p. 4, the 150 pF is not): Q = 150 pF × 8 kV = 1.2 µC. Shared onto a rail capacitor it is a step of Q/C (computed): 0.33 V on 3.6 µF (3V3_AUX, effective value from #68, UNVERIFIED for the part now on the schematic), 1.2 V on C12 (VBAT+, 1 µF), 12 V on C18 (VREF, 0.1 µF), and unbounded on AX and VSWITCH, which have no capacitor.

**Reading:** on 3V3_AUX and VBAT+ the existing capacitors already hold an 8 kV contact discharge to about a volt; the clamps there add surge protection, not ESD protection. On VREF, AX and VSWITCH the clamp is the only thing between a strike and the IC.

## #72 and #55: ESD and surge protection (TPD4E1U06 on every signal line, TVS0500 on VBAT+)

**(1) Proposal.** The 2026-11-12 design (comment on #72, replacing the v3.1 plan and covering #55): one TPD4E1U06DBVR on every signal line at J2, J3 and J4, clamp at the pin and then 330 Ω on J2's six signal lines, clamp only on AX, VREF and VSWITCH, the TVS0500DRVR from VBAT+ to GND on the GND side of Q1, the TPD4E1U06 in place of the SP0503BAHTG on USB, a B.Cu GND plane, and ST USBLC6-4SC6 as a second source on the same pads except on AX.

**(2)–(3) Requirements and whether the proposal meets them.**

| Line | Requirement | Datasheet value | Meets? | How verified |
|---|---|---|---|---|
| All clamps | Working voltage above the line's highest normal voltage | VRWM 5.5 V (TPD4E1U06 §5.6) against 3.3 V logic, 1.8 V VREF, 2.048 V AX, ≤ 5.25 V VBUS (USB 2.0 Table 7-7, p. 178) and VSWITCH ≤ VMAIN | Yes | datasheets, netlist |
| J2 TX, RX, ADC, GPIO | Residual into the ATmega below what its pin survives | Clamp 15 V at 3 A, then 330 Ω: (15 − 3.8)/330 = 34 mA, under the 40 mA DC pin rating (DS40002070B p. 326) | Yes, with the resistor | computed |
| J2 SDA_EXT, SCL | Same, plus I2C levels | VIL 0.3 VDD = 0.99 V at 3.3 V; noise margin 0.1 VDD at LOW (UM10204 Rev. 7.0, Table 10 p. 43; §7.3 p. 53); ATmega VIL 0.3 VCC, Cb ≤ 400 pF, Ci ≤ 10 pF (DS40002070B Table 28-16, p. 336) | Yes for pull-ups ≥ about 1.6 kΩ on the sensor side (see below) | computed |
| J2 3V3_AUX | Clamp below TPS7A05's OUT limit | OUT abs max 3.6 V (SBVS254D §6.1); clamp VBR 6.5 V min | **No for DC overvoltage**; for ESD the rail's 4.8 µF does the work (above) | datasheets |
| J3 AX | Leakage offset on the MCP3421 | 10 nA max × 5 kΩ = 50 µV = 3.2 LSB (2026-11-12 report F6; 5 kΩ is its ESTIMATE); MCP3421 ESD ≥ 6 kV HBM; VIN+ abs max VDD + 0.3 V | Leakage yes; the residual (about 30 V at 20 ns, Fig. 5-3) goes straight into VIN+, as designed | datasheets |
| J3 VREF | Residual into the ATmega ADC3 pin | Pin abs max 3.8 V at 3.3 V; no series element; residual 15–30 V for tens of ns | **Marginal**: depends on the ATmega's undocumented internal ESD structure (the datasheet gives no HBM figure; searched) | datasheet |
| J3 VSWITCH | Clamp below MIC94090's 6 V | VBR 6.5 V min | No for DC; yes for ESD | datasheets (MIC94090 UNVERIFIED) |
| J3 VBAT+ | TVS working voltage above the pack | TVS0500 VRWM 5 V (SLVSED2C §7.4); pack 4.95 V fresh (#72) | Yes, by 0.05 V | datasheet, issue |
| J3 VBAT+ | Clamp below the loads' abs max | TVS0500 VCLAMP 8.6 typ / 8.8 max V at 24 A, 9.2 / 9.5 V at 43 A; VBR 7.5 min (SLVSED2C §7.6 p. 6). Loads: TPS79733 VIN 6 V, TPS22916 VIN 6 V, Q1 VGS ±20 V, C12 25 V | **No**: the clamp sits 2.6–3.5 V above the two regulators' 6 V | datasheets |
| J3 VBAT+ | Input slew | TVS0500 max slew 2.5 V/µs at 27 °C, 0.7 V/µs at 105 °C; faster edges make it conduct for "a few microseconds ... This will not cause any harm to the system or to the device" unless they recur (SLVSED2C §7.6 p. 6, §8.5.3 p. 10) | Yes: a pack connection is a rare, single edge | datasheet |
| J3 VBAT+ | Sleep leakage | 0.07 typ / 5.5 max nA at 27 °C, 6.5 / 220 nA at 85 °C (SLVSED2C §7.6) | Yes | datasheet |
| J3 VBAT+ | Reversed pack | TVS from VBAT+ to board GND, Q1 low-side: with a reversed pack Q1's gate is at the lower potential and its body diode (anode at source, GND) blocks, so board GND floats and the TVS carries nothing | Yes | netlist reasoning |
| J4 D+, D− | Capacitance | USB 2.0 §7.1.6.1 (p. 142): CINUB ≤ 100 pF per line at the connector, D+/D− within 10 %; Table 7-7 (p. 178) | Yes: 12 pF + 1 pF max clamp + transceiver and trace; clamp mismatch ΔCIO 0.07 pF max | spec, datasheet |
| J4 D+, D− | Residual into USBDP/USBDM | Abs max 3.63 V, HBM 2 kV (FT_000565 v1.6 p. 14); 27 Ω and 12 pF behind the clamp | Same order as today's reference designs | datasheet |
| J4 VBUS | Working voltage | VBUS 4.75–5.25 V (USB 2.0 Table 7-7); VRWM 5.5 V; pin 5 of the TPD4E1U06 is NC, so VBUS needs one of the four channels | Yes, as written ("VBUS on one channel and on pin 5") | datasheet |
| All | Cold | TPD4E1U06 −40 to 125 °C; TVS0500 −40 to 125 °C; USBLC6-4 Tj −40 to 125 °C (DocID11068 Rev 7, p. 2) | Yes | datasheets |

I2C series resistor, computed (verified inputs: UM10204 Rev. 7.0 Table 10 and §7.3; the 0.1 V ATmega output low at a few mA is an ASSUMPTION, not a datasheet figure): with 330 Ω between J2.10 and the board's SCL, the J2 side sits at VOL + 330 Ω × (3.3 − VOL)/(Rp_ext + 330 Ω) while the ATmega pulls low. For VIL 0.99 V less the 0.33 V noise margin, the J2 side must stay below 0.66 V, which holds for a sensor's own pull-up Rp_ext ≥ about 1.56 kΩ. A common 2.2 kΩ pull-up gives about 0.5 V; a 1 kΩ one gives about 0.9 V and fails the noise margin. The 2026-11-12 report's 0.6 V for 2.2 kΩ is the same order.

USBLC6-4 as the second source (verified, ST DocID11068 Rev 7, Nov 2015, p. 2): IRM 10 typ / 150 max nA at 5.25 V; Ci/o-GND 3 typ / 4 max pF at 1.65 V. ST's surge example (§2.1–2.2, p. 4) works through the rail-to-rail path with VBUS at +5 V; the datasheet does not describe operation with pin 5 floating (searched for "floating", "not connected", "open": no hits), so the plan's "pin 5 unconnected on J2 and J3" remains UNVERIFIED as an ST-supported configuration.

**Reading.**
1. The TPD4E1U06 choice is sound on every line it protects. Leakage, capacitance, working voltage and cold limit all pass with margin.
2. The TVS0500 cannot keep VBAT+ below the 6 V abs max of U6 and U8 in a surge: it is built to start clamping at 7.5 V. No 5 V part with nA leakage clamps lower (the 2026-11-12 search found none). The TVS0500 still diverts the surge current that would otherwise flow through U6/U8; it narrows the overstress rather than removing it. This is a limit of the part class, not of the plan, and it supports #72's rule of no surge claim without a test.
3. VREF is the weakest line: residual voltage goes straight into ATmega PA3 with no resistor. A resistor between the `VREF` node and U1.34 only, not in the excitation path to J3.6, would protect the ATmega pin without affecting the sensor (PROPOSAL: 1 kΩ; the ATmega's 1 µA pin leakage, DS40002070B Table 28-1, times 1 kΩ is 1 mV, against a 3.2 mV LSB). It needs the VREF net split in two on the schematic.
4. The 3V3_AUX and VSWITCH channels are useful for ESD and harmless, but do not protect against a wiring fault that puts more than 3.6 V (3V3_AUX) or 6 V (VSWITCH) on those pins.

**(4) Elsewhere.** Firmware: none. Sleep: at most 4 × 10 nA on TX, RX, ADC and GPIO if held high, 5.5 nA (27 °C) to 220 nA (85 °C) for the TVS0500 (above). Board area: 143 mm² at today's density (2026-11-12 report), inside #85's budget. The ground plane changes every GND route and is the largest layout cost.

**(5) Questions for Andy.** Q1: accept the TVS0500's 7.5–9.5 V clamp above U6/U8's 6 V? Q2: split VREF to add a series resistor at U1.34 only? Q3: keep USBLC6-4 as the second source given that ST does not document pin 5 floating, or ask ST?

## #56: USB D+/D− impedance

**(1) Proposal.** The body asks for 90 Ω coupled routing (0.35 mm / 0.15 mm). Andy's comment keeps today's circuit and makes it a routing note for v4: side by side, matched length, over the B.Cu plane, short.

**(2)–(3) Requirements.** USB 2.0 Table 7-9 (p. 180): full-speed TFR and TFF 4–20 ns (verified; the comment marked 4 ns UNVERIFIED and it is now confirmed). The "90 Ω ±15 %" line in §7.1.6.1 (p. 142) is written for the transmission line of a downstream-facing port (host or hub), not for a device. A device's limit is CINUB ≤ 100 pF per line with D+/D− matched within 10 % (§7.1.6.1). The comment's measured traces (17.6 and 19.1 mm) are far shorter than a 4 ns edge, so the proposal as Andy amended it meets the spec.

A finding the issue does not raise: USB 2.0 §7.1.6.1 says an edge-rate capacitor "must be placed between the transceiver pins and RS". Margay's C7/C8 (12 pF) sit on the connector side of R3/R4 (netlist). FTDI's own Figure 6.1 (FT_000565 v1.6, p. 19) puts its 47 pF on the connector side too. Margay follows the chip maker's reference, against the letter of the USB spec. Fifty boards built this way have worked, as far as the record shows.

**(4) Elsewhere.** Moving C7/C8 to the U2 side of R3/R4 costs nothing in parts. It is a schematic and layout change only.

**(5) Question.** Q4: in v4, move C7/C8 to the FT231X side of R3/R4 (USB 2.0 §7.1.6.1), keep FTDI's placement, or drop them (they are optional in both documents)?

## #52: bypass capacitor at the MCP3421 (U14)

**(1) Proposal.** 0.1 µF from U14 VDD to GND at the pin (plus 1 µF optional), now on v4's top side.

**(2) Requirements (verified, MCP3421 DS22003E).** §3.2 (p. 9): VDD "requires an appropriate bypass capacitor of about 0.1 µF (ceramic) to ground. An additional 10 µF capacitor (tantalum) in parallel is also recommended". §6.1.1: both "should be placed as close to the VDD pin as possible (within one inch)". The issue quotes "section 4.4"; the text is in §3.2 and §6.1.1.

**(3) Meets?** Yes, with the existing 0.1 µF BoM line (GCM155R71C104KA55D, X7R 16 V). The issue's suggested GRM155R71A104KA01D is described as "100 V, X5R", but by Murata's code R7 is X7R and 1A is 10 V (from memory of Murata's part-number scheme, UNVERIFIED). Use the existing line in any case. The 10 µF recommendation is met in spirit by C15 on 3V3_AUX, which sits within an inch on a 50.8 mm board (layout, UNVERIFIED until placed). Cold: X7R and X5R are rated to −55 °C (from memory).

**(4) Elsewhere.** One 0402 on top. No firmware or sleep change (3V3_AUX is off in sleep).

## #53: bypass capacitors at the SD card (J1)

**(1) Proposal.** The body asks for 10 µF 0402 X5R 6.3 V plus 0.1 µF at J1's VDD and cites the SD Physical Layer spec for "at least 100 µF". The room study changed it to 0.1 µF plus 4.7 µF 0603 (the C15 line).

**(2)–(3) Requirements.** TPS7A05 output capacitor 0.47–22 µF (SBVS254D §6.3, p. 6, verified). With C15 4.7 + C16 0.1 + 0.1 + 4.7 µF the rail is 9.6 µF nominal (computed), inside the range. **A 100 µF part on 3V3_AUX, as the body's spec citation implies, would exceed the TPS7A05's 22 µF maximum.** The SD spec's "100 µF" was not checked (the spec was not downloaded; UNVERIFIED). Sensors wired to J2.2/J2.8 add their own capacitance to the same rail, which is outside the board's control.

**(4) Elsewhere.** 3V3_AUX is switched (U7 EN from PC6): more capacitance lengthens the rail's turn-on and raises the inrush from VMAIN at each wake. Not quantified here (power agent's area).

**(5) Question.** Q5: confirm that nothing over about 12 µF more is ever added to 3V3_AUX, so the TPS7A05's 22 µF limit holds with sensor capacitance on J2.

## #67: C5 to the FT231X's VCC (v3.1.0, schematic done)

Verified in the netlist: `Net-(U2-VCC)` is C5.1, D1.C, U2.12. FTDI's Figure 6.1 (FT_000565 v1.6, p. 19) shows 100 nF and 4.7 µF on VCC and 100 nF on 3V3OUT/VCCIO; Margay has C5 (0.1 µF) on VCC, C9 (0.1 µF) on 3V3_FTDI, and the bulk on VUSB ahead of D1. FT231X VCC abs max 5.5 V (Table 5.1, p. 14) is above VBUS's 5.25 V. USB 2.0 Table 7-7 (p. 178) bounds the upstream port's bypass capacitance CRPB at 1.0–10.0 µF, which the issue's 4.8 µF meets. Meets the datasheet. Nothing open beyond the layout pass.

## #68: C15 on the 4.7 µF 0603 line (v3.1.0, schematic done)

Verified: C15 is GRT188R61C475KE13J on the schematic (BoM export). TPS7A05 COUT 0.47–22 µF (SBVS254D §6.3). By Murata's code (from memory, UNVERIFIED) R6 is X5R, rated −55 to 85 °C, which meets the −40 °C rule.

**Fault in the record, not in the part:** the issue body's "3.57 µF at 3.3 V" belongs to GRM188Z71C475KE21D, the part it proposed. The schematic carries GRT188R61C475KE13J, and the comment's "about 3.6 µF effective" was not recomputed for it. Its DC-bias curve was not checked here (UNVERIFIED). Question Q6: recompute C15's effective capacitance at 3.3 V for the part actually chosen.

## #40: switch SCL as well as SDA

**(1) Proposal.** Isolate the external I2C segment fully by switching SCL too: a second SN74LVC1G3157, a dual SPDT (TS5A23157 suggested from memory), or an I2C mux (PCA9543).

**(2) Datasheet facts (verified).**

| Part | Package | Ron at 3 V | Cio | Leakage | Temperature | Source |
|---|---|---|---|---|---|---|
| SN74LVC1G3157 (U4 today) | SC70-6 (DCK) | 9 Ω (VI 0 V) to 20 Ω (VI 3 V) max, −40 to 125 °C | 5.2 pF off, 17.3 pF on (at 5 V) | ±1 µA | −40 to 125 °C (DCK) | SCES424O, Jun 2025, PDF p. 8–9; ROC p. 6 |
| TS5A23157 (proposal) | VSSOP-10 (DGS) 3 x 3 mm, or UQFN-10 (RSE) 2 x 1.5 mm, leadless | 18 Ω max at 25 °C, 23 Ω max −40 to 125 °C (3 V, 24 mA) | not extracted | ±1 µA | −40 to 125 °C | SCDS165F, Jan 2019, §6.3 and §6.6 (PDF p. 7) |
| PCA9543A (mux) | TSSOP-14 5.0 x 4.4 mm, or SOIC-14 | – | – | – | −40 to 85 °C; VCC 2.3–5.5 V | SCPS169B, PDF p. 1 and 4 |

The TS5A23157 exists and is a dual SPDT as the comment guessed (now verified). Its select inputs IN1 and IN2 are separate, so both can be driven from the one SDA_CTRL pin (PC5).

**(3) Meets?** Electrically yes. Ron of 20–23 Ω adds 3 mA × 23 Ω = 69 mV to an I2C low (computed), well inside the 0.33 V noise margin. Two findings the issue does not cover:
1. **Pull-ups.** Today R16 pulls the one shared SCL net and R15 pulls SDA on the ATmega side of U4. With SCL switched, the deselected segment's SCL and SDA both float, since neither `SDA_OB`, `SDA_EXT` nor a switched SCL would carry a pull-up. Each segment needs its own pull-ups, or the common-side pull-ups must stay and the idle segment is left floating (the BME280, RTC and MCP3421 inputs would then float while their segment is deselected).
2. **Power-off.** U4 runs on 3V3_AUX, which is off in sleep, so the switch isolates nothing while the board sleeps. The BME280 forbids holding "any interface pin (SDI, SDO, SCK or CSB) at a logical high level when VDDIO is switched off" (BST-BME280-DS002 rev 1.24, Feb 2024, PDF p. 14), and the MCP3421's inputs are limited to VDD + 0.3 V. Neither a second switch nor a mux changes that; it is a firmware rule (the ATmega must not drive or pull SCL/SDA high while 3V3_AUX is off). Whether the library meets it was not checked here.

**(4) Elsewhere.** Firmware: none with a switch, since the library drives one select pin (`I2C_SW = 21`, Margay_Library/src/Margay.cpp lines 40 and 94, verified) and a tied second select follows it. A PCA9543A needs a driver and takes an I2C address (0x70–0x73, from memory). Area: the comment's 12.8 or 21.7 mm² plus a second jumper. The UQFN-10 version of the TS5A23157 is leadless, which is fine on the machine-assembled top.

**(5) Question.** Q7: if SCL is switched, which segment keeps R16, and does each segment get its own pair of pull-ups?

## #59: main crystal placement and load capacitance

**(1) Proposal.** Move XTAL1 to within 2 mm of U1's XTAL pins, C2/C3 between crystal and MCU, no vias, a GND guard ring, away from SPI. #85 makes about 87 mm² of room under U1.

**(2) Requirements.**
- Crystal: ECS-80-12-30-JGN-TR, 8 MHz, CL 12 pF, ESR 100 Ω, ±20 ppm, −40 to 85 °C. Source: Digi-Key listing as quoted by a web search (Digi-Key returned 403 to a direct fetch; the ECS datasheet was not found). UNVERIFIED against ECS's own document. A web result shows the JGM suffix is −20 to 70 °C, so the "N" suffix is the one that meets the −40 °C rule (UNVERIFIED).
- ATmega1284P (verified, DS40002070B): C1 = C2, value "depends on the crystal ... the amount of stray capacitance, and the electromagnetic noise" (§9.2.3, p. 40). Full-swing oscillator: 0.4–20 MHz, C1/C2 12–22 pF, VCC 2.7–5.5 V (§9.4, Table 9-5, p. 42). Low-power oscillator, 8–16 MHz: 12–22 pF (Table 9-3, p. 41).
- Fuses: MightyCore's `1284.menu.clock.8MHz_external` sets low fuse 0xF7, CKSEL 0111, the full-swing oscillator (MightyCore/avr/boards.txt line 142, verified). That Margay's bootloader uses this entry was not checked (UNVERIFIED).

**(3) Meets?** C2 = C3 = 12 pF (CGA2B2C0G1H120J050BA, C0G) is at the bottom of the ATmega's 12–22 pF range. The crystal's load is C2·C3/(C2 + C3) + Cstray = 6 pF + Cstray (computed). Meeting its 12 pF rating needs 6 pF of stray, more than the 2–5 pF usual for a short layout (from memory). **Moving the crystal closer, as #59 asks, lowers the stray and pulls the oscillator further from its rated load**, so it runs slightly fast. The size of the offset needs the crystal's motional and shunt capacitance, which no document here gives. Timekeeping is the DS3231M's job, so a few tens of ppm on the main clock costs UART baud accuracy only, which is far inside UART tolerance (reasoning).

**(4) Elsewhere.** If C2/C3 change, a new C0G value line (PROPOSAL: 15 or 18 pF, giving 7.5–9 pF plus 2–5 pF stray, nearer 12 pF). Measuring it is cheap on a built board: count the main clock against the DS3231M's 1 Hz SQW on RTC_INT (PB2). CLKO is on PB1, which carries SD_CD, so it is not usable for this.

**(5) Question.** Q8: keep 12 pF, or move C2/C3 to 15–18 pF with the closer placement (and measure one board first)?

## #57: BME280 (U12) placement

**(1) Proposal.** Move U12 away from U2 (FT231X) and U6 (TPS79733), to a corner; thermal relief under it; a 1 MΩ pull-down on SDO; J2 as a thermal break; SHT40/SHT45 as an alternative. #85 puts U12 in the new bottom-left corner, about 41.5 mm from U2 and 35–39 mm from U6.

**(2) Requirements (verified, BST-BME280-DS002 rev 1.24, Feb 2024).** Operating −40 to 85 °C (PDF p. 2 and 12); temperature "depends on the PCB temperature, sensor element self-heating and ambient temperature and is typically above ambient" (p. 12). The issue's "~1.5 °C at 1 Hz" is not in this revision (searched for "self": one hit, the sentence above), so it is UNVERIFIED. SDO "cannot be left floating" (p. 33); SDO to VDDIO gives address 0x77.

**(3) Meets?** The move meets the datasheet's intent. **Proposal 3 conflicts with the schematic:** SDO is already tied to 3V3_AUX (netlist), so it does not float, and the library opens the sensor at 0x77 (`bme280.begin(0x77)`, Margay.cpp, verified). A pull-down would either sit in parallel with the tie (drawing 3.3 µA whenever 3V3_AUX is on) or, if the tie were removed, change the address to 0x76 and break the firmware. Drop it. Proposal 2 (no copper under U12) conflicts with #72's B.Cu GND plane, which would conduct heat from U2 and U6 to U12. A plane cutout or slot around U12 is the usual answer (PROPOSAL).

**(4) Elsewhere.** No firmware change for the move. An SHT4x replacement would need a new driver, a new footprint and a different humidity-plus-temperature part (no pressure), which is a larger change than placement. Its datasheet was not checked here.

**(5) Question.** Q9: cut the GND plane around U12 in v4?

## #76: replacing the FT231X (fallback only)

**(1) Proposal.** Stay on FTDI (Andy, 2026-11-11 and 2026-11-12); CP2102N, FT234XD or a Microchip bridge only if supply forces it.

**(2)–(3) Verified for the fallback.** FT231X: ambient −40 to 85 °C; "DC Input Voltage – High Impedance Bi-directional (powered from VCCIO)" −0.3 to +5.8 V (FT_000565 v1.6 Table 5.1, p. 14). CP2102N (Rev 1.5, on disk): operating ambient −40 to 85 °C; I/O pins limited to VIO + 2.5 V when VIO < 3.3 V (abs max table, line 813 of the text), so 2.5 V when unpowered, which confirms the issue's problem with the ATmega's idle TX at 3.3 V. CP2102N's own reference figures place ESD protection on the USB pins (datasheet text at lines 378 and 422). No new fault: the issue's statements check out.

**(4) Elsewhere.** A swap to the CP2102N needs the issue's input buffer. The TPD4E1U06 at J4 serves any of the bridges.

## #75: screw terminals (On Shore OSTVN against Phoenix MPT 0,5)

**(1) Proposal.** Ask On Shore which cold rating is right and ask Phoenix about wire range, then choose v4's terminal and second source.

**(2) Requirements (from the 2026-11-11 extraction reports in `sourcing-brands/`, not re-fetched).** Phoenix MPT 0,5: −40 to 105 °C with derating; pin 0.5 x 0.9 mm; recommended hole 1.1 mm; wire 0.14–0.5 mm² (IEC), 30–20 AWG (UL); pull-out > 10 N at 0.14 mm². On Shore OSTVN: drawing −40 to 115 °C, Digi-Key −30 to 105 °C; pin 0.90 x 0.40 mm; all three makers of this design recommend a 1.30 mm hole; wire 30–18 AWG.

**(3) Verified against the library.** The board now uses `1X10_SCREW_2.54_D1.1` and `1X06_SCREW_2.54_D1.1`: 1.524 mm pad, 1.1 mm drill (nw-cold-silicon, verified). That is Phoenix's hole. **On Shore/Anytek/GCT parts are drawn for 1.30 mm.** Their pin diagonal is 0.985 mm nominal and up to 1.077 mm at drawing tolerance (On Shore report), against a 1.1 mm drill that plates down to about 1.05 mm (25 µm wall, an ASSUMPTION). A second source from the OSTVN family therefore needs a larger hole and pad: 1.3 mm in a 1.524 mm pad leaves 0.112 mm of ring, so the pad must grow. A dual-source land (PROPOSAL: 1.3 mm drill, about 1.9 mm pad, leaving 0.64 mm between pads at 2.54 mm pitch) takes both families.

**(4) Elsewhere.** A footprint build rule in NW-Cold-Silicon if the land changes. The earth-lug wire (14 AWG, #72) fits neither terminal (both stop at 18–20 AWG), which supports the plated-H1 lug proposal.

**(5) Question.** Q10: is the second source to be a drop-in on one land? If so, a new 1.3 mm land.

## #85: the 50.8 x 40.64 mm outline

Nothing in this check's datasheets bears on the outline itself. Two interactions found above: the B.Cu GND plane (#72) against the BME280's thermal isolation (#57), and the crystal's move under U1 (#59) against C2/C3's value. The area budget (2026-11-12) already counts the ESD parts at 143 mm². Not re-measured here.

## #29: silkscreen

No datasheet requirement applies. The "Ax" label cut by vias is a layout fix; KiCad clips silkscreen over exposed copper at plot time when "Subtract mask from silkscreen" is set (from memory, UNVERIFIED). Not checked further.

## #77: BT1 on MPD's land pattern (v3.1.0)

Verified against MPD drawing BK-916 rev E (10/24/18, `sourcing-brands/MPD-BK-916-drawing-revE.pdf`): four 2.5 x 2.5 mm pads, 17.8 mm overall, Ø10.2 mm negative contact pad "NICKEL OR GOLD PLATED", phosphor bronze, "TEMPERATURE RANGE: -40°C TO +270°C". `nw-cold-silicon:MPD_BK-916` has pads at x ±7.65 mm (outer edge ±8.9 mm, 17.8 mm overall), y ±1.5 mm, 2.5 x 2.5 mm, and a Ø10.2 mm round GND pad (verified from the .kicad_mod). The land matches the drawing; the cold rating meets −40 °C. The schematic still assigns `LINX_BAT-HLD-012-SMT` to BT1 with MPN BK-916-TR (BoM export), as the issue says (pending).

The drawing asks for a nickel- or gold-plated negative pad. ENIG meets that; HASL (tin-lead or lead-free tin) does not. The board's surface finish was not checked here. Question Q11: what finish does the fab order specify?

## Ranked findings (a fault that would make a bad board first)

1. **TVS0500 clamp above the VBAT+ loads' abs max** (#72): 8.6–9.5 V in a surge against 6 V for TPS79733 and TPS22916. No better part was found; the plan should say plainly that this protects against ESD (where C12 already holds the step to about 1.2 V) and narrows, not removes, surge overstress. Not a board-killer for ESD; a limit for surges.
2. **VREF residual goes straight into ATmega PA3** (#72): the only clamp-only line that ends at an ATmega pin. A resistor at U1.34 only (PROPOSAL, 1 kΩ) fixes it without touching the excitation.
3. **#40 as written leaves segments without pull-ups** once SCL is switched, and does nothing while 3V3_AUX is off. Needs a pull-up plan before it goes on the board.
4. **#57's SDO pull-down conflicts with the schematic and firmware** (SDO tied to 3V3_AUX, firmware at 0x77). Drop that item. Its "no copper under U12" conflicts with #72's plane: plan a cutout.
5. **#59 makes the crystal's load mismatch larger**: 12 pF caps with a 12 pF crystal already need 6 pF of stray. Consider 15–18 pF with the closer placement; measure against the RTC's 1 Hz first.
6. **#75: the 1.1 mm drill fits Phoenix only**; an On Shore-family second source needs a 1.3 mm hole and a bigger pad.
7. **#53's "100 µF" would break the TPS7A05's 22 µF limit**; the room study's 0.1 + 4.7 µF is inside it.
8. **#68's effective capacitance was computed for a different part** than the one on the schematic.
9. **USB edge capacitors on the connector side of the 27 Ω** (#56): against USB 2.0 §7.1.6.1, with FTDI's reference. No known failure.
10. **USBLC6-4 with pin 5 floating** is not described by ST; the second source on J2/J3 is UNVERIFIED in that configuration.
11. **#52's suggested capacitor is mis-described** (X7R 10 V, not X5R 100 V); use the existing GCM155R71C104KA55D line.

## Questions for Andy

Q1 Accept the TVS0500 clamping above U6/U8's 6 V (no better nA-leakage part exists)? Q2 Split VREF to put a series resistor at U1.34 only? Q3 Keep USBLC6-4 as the J2/J3 second source with pin 5 floating, or ask ST? Q4 Move C7/C8 to the FT231X side of R3/R4, keep FTDI's placement, or drop them? Q5 Confirm a cap of 22 µF total on 3V3_AUX, sensors included. Q6 Recompute C15's effective value for GRT188R61C475KE13J. Q7 If SCL is switched, where do the pull-ups go? Q8 C2/C3 at 12 pF or 15–18 pF? Q9 Cut the GND plane around U12? Q10 One dual-source terminal land (1.3 mm) or Phoenix only? Q11 The board's surface finish (ENIG or HASL) for BT1's contact pad.

## Sources checked

Datasheet folder (new downloads): `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/` (files from this agent are prefixed `3b-` where another agent might also write the same name).

- Issues #72 #55 #56 #52 #53 #40 #59 #57 #76 #75 #85 #29 #67 #68 #77: `gh issue view N --comments` and `--json body` (read 2026-12-10). #85 and #29 and #77 have no comments.
- `NW-Status/studies/okapi-hardware-audit/sources/2026-11-12-margay-v4-esd-agent-report.md` (read in full; its "Not checked" list is the starting point of this check).
- Schematic: copies of `Project-Margay/Hardware/KiCAD/*.kicad_sch` at HEAD 74eb104 in scratchpad `3b/`; `kicad-cli sch export netlist` -> `3b/net.xml`, dumped per net to `3b/nets.txt`; `kicad-cli sch export bom` -> `3b/bom.csv`.
- TI, via `https://www.ti.com/lit/ds/symlink/<part>.pdf` (curl, 2026-12-10): TPD4E1U06 SLVSBQ9E (Oct 2026); TVS0500 SLVSED2C (Nov 2019); SN74LVC1G3157 SCES424O (Jun 2025, saved as `3b-sn74lvc1g3157.pdf`; the first copy was truncated, probably a concurrent write); TS5A23157 SCDS165F (Jan 2019); TPS7A05 SBVS254D; TPS797 SLVS332J; TPS22916 SLVSDO5F (Dec 2021); PCA9543A SCPS169B. TPS2104 SLVS235A from `NW-Status/studies/sourcing-brands/`.
- Diodes DMG3404L ds31787 (diodes.com, curl): downloaded. Microchip MCP3421 DS22003E (ww1.microchip.com): downloaded. Bosch BME280 bst-bme280-ds002 (bosch-sensortec.com): downloaded. ST USBLC6-4 (st.com/resource/en/datasheet/usblc6-4.pdf): downloaded (the 2026-11-12 report found st.com timing out; it answered today).
- Dead ends: NXP UM10204 (nxp.com returns an HTML page to curl); Analog MAX6070-MAX6071.pdf (curl no file); Microchip MIC9409x guessed URL (HTML).

- Microchip ATmega164A/PA/324A/PA/644A/PA/1284/P DS40002070B (2020), `ww1.microchip.com/downloads/en/DeviceDoc/ATmega164A_PA-324A_PA-644A_PA-1284_P_Data-Sheet-40002070B.pdf`: read §9.2–9.4, §23.7.1, §28 abs max, Table 28-1, Table 28-16. No HBM figure in the document (searched).
- USB 2.0 Specification Revision 2.0, copy at `https://www.pjrc.com/tmp/usb20.pdf` (usb.org hosts it in a zip): §7.1.6.1 p. 142, Table 7-7 p. 178, Table 7-9 p. 180.
- NXP UM10204 Rev. 7.0 (1 Oct 2021): curl got HTML; WebFetch saved the PDF, copied to `3b-um10204.pdf`; Table 10 p. 43–44, §7.3 p. 53.
- FT231X FT_000565 v1.6 and CP2102N Rev 1.5 from `sourcing-brands/` (on disk).
- MPD BK-916 rev E drawing from `sourcing-brands/` (on disk); `NW-Cold-Silicon/nw-cold-silicon.pretty/MPD_BK-916.kicad_mod` and `1X10_SCREW_2.54_D1.1.kicad_mod` read.
- `sourcing-brands/2026-11-11-screw-terminals-phoenix-agent-report.md`, `-onshore-agent-report.md`, `2026-11-11-coin-holder-search-agent-report.md`: read the relevant rows.
- `okapi-hardware-audit/margay-v4-board-size.md` and `DECISIONS.md` (grep for these issues): read.
- Issue #70 body (to check whether its 100 µF lands on 3V3_AUX: it does not, it is on VBAT).
- `MightyCore/avr/boards.txt` line 142 (8 MHz external, low fuse 0xF7); `Margay_Library/src/Margay.cpp` (I2C_SW, `bme280.begin(0x77)`).
- ECS-80-12-30-JGN-TR: Digi-Key detail page 403 to WebFetch (dead end); web search gives Digi-Key's 8 MHz / 12 pF / 100 Ω / ±20 ppm / −40 to 85 °C; ECS datasheet for this part number not found (dead end).
- MIC94090: microchip.com guessed URLs returned HTML (dead end); 6 V VIN abs max from a web-search summary only.
- MAX6070: analog.com, two URL spellings, curl produced no file (dead end); not checked.
- Not checked: SD Physical Layer spec (the "100 µF" claim in #53), Sensirion SHT4x, Murata DC-bias curve for GRT188R61C475KE13J, the board's surface finish.
