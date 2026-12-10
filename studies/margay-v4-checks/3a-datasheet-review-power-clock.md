Status: COMPLETE

# Check 3a: datasheet review of the power and clock changes for Margay v4

2026-12-10. Twelve Project-Margay issues (#66, #70, #71, #73, #9, #50, #48, #61, #69, #51, #64, #84) checked against the datasheets of the parts they touch, and against the current KiCad schematic net by net (Project-Margay HEAD 74eb104, netlist exported with kicad-cli). Requirements are taken from datasheets only; the firmware (Margay_Library 63bbec9, NW_Logger 000ffce, Arduino_Boards NorthernWidgetAVR core) was read only where a change depends on pin behavior. No simulation (the SPICE agent covers the power path).

**What this gives the v4 board.** Ten of the twelve changes meet every datasheet requirement found, as written or with a small correction noted in their sections. Two faults would reach a v4 board if it were built from today's schematic or from the issues as written: (1) D4 already charges the CR1220 with nothing in series (the change #70 completes, and must land); (2) the DS3231M's minimum VCC fall time is violated at every sleep, and none of the planned changes fixes it. One dependency is hard: #66 works only with #50's change (3V3OUT off 3V3_FTDI) on the same board.

How to read the tags: **verified** means read this session in the document named, or exported from the schematic; **computed** means arithmetic on verified numbers (inputs named); **interpretation** marks what I think a measurement means; **proposal** marks a value or threshold I chose; **UNVERIFIED** marks anything not checked here.

## Ranked findings (a fault that would make a bad board first)

1. **D4 charges the coin cell, as drawn today** (#70). verified (netlist): `Net-(BT1-+)` joins BT1+, C19, C20, D4 cathode and RTC1.6 (VBAT); D4's anode is on 3V3. Nothing is in series with the cell. A board built from the v3.1 KiCad schematic as it stands would charge a primary lithium cell from 3V3. #70's second BAT43WS and 1 kΩ must land on the same board as D4, or D4 must come off.
2. **3V3_AUX falls through the DS3231M's power-fail window about five times faster than the datasheet's minimum, at every sleep, on v3.0 and on v4 as planned** (#70, #71, #73 do not change it). verified: DS3231M 19-5312 Rev 5, AC Electrical Characteristics, Power Switch, p3: "VCC Fall Time, VPFMAX to VPFMIN, tVCCF, 300 µs min"; VPF 2.45-2.70 V (p3). verified: U7 is TPS7A0533**P**DBVR (BoM), whose P option "connects a 120-Ω resistor to ground when the device is disabled" (SBVS254D §7.3.2). verified (netlist, BoM): 3V3_AUX carries C15 4.7 µF (GRT188R61C475KE13J) and C16 0.1 µF. computed: τ = 120 Ω × 4.8 µF = 0.58 ms; 2.70 to 2.45 V takes τ·ln(2.70/2.45) = 56 µs at nominal capacitance (35 µs at 3 µF effective), loads ignored, which only make it faster. TPS7A05's COUT ceiling is 22 µF (SBVS254D §6.3), which still gives only 257 µs. The DS3231M datasheet does not say what happens if tVCCF is violated. This was found in the 2026-11-10 cold diagnosis (`okapi-hardware-audit/sources/2026-11-10-jonas-cold-adjudication.md`, M7: "verified violation, effect unknown"), and no issue carries a fix. With #70, VBAT is held near 3.1 V by the main supply, so the handover no longer loads a cold cell (interpretation), but the datasheet requirement is still unmet. Options are in question Q1.
3. **#66 depends on #50: 3V3OUT must leave 3V3_FTDI on the same board.** verified (netlist): 3V3_FTDI joins Q2 drain, C9, U10 IN+, and U2 pins 10 (3V3OUT), 11 (RESET#), 20 (VCCIO). With USB present, Q3 holds Q2's gate low, so Q2 conducts in either direction. With #66 and no battery, VSYS ramps over about 0.4 s behind the TPS22917, while the FT231X is powered at once from VUSB through D1. If 3V3OUT stays on 3V3_FTDI, the FT231X's 3.3 V regulator ("maximum current of 50mA", FT_000565 v1.6 §4 p11) drives the core 3V3 through Q2 for that 0.4 s, which is the very path #66 exists to remove. Interpretation (not in SLVS332J): it would also drive U6's output while U6's input (VSYS) is near 0 V. #66 lists this as an open point; it is a requirement.
4. **#61's watchdog period bound leaves out the timer's temperature drift.** verified: TPL5010 SNAS651A §7.5 p6: "Oscillator Accuracy over temperature, -40°C ≤ TA ≤ 105°C, ±100 typ, ±400 max ppm/°C". computed: from 25 °C to -40 °C at 400 ppm/°C is 2.6 %, so 57.6 kΩ gives 571-638 s worst case, not 586-622 s. The firmware's "longest blocking task" bound should be about 571 s, not 586 s.
5. **#66's sleep budget leaves out U_A's CE current, which comes from the battery.** verified: LM66100 SLVSEZ8A §6.5 p5: "CE Pin Leakage Current, VCE > VIN + 80mV, 400 typ, 610 max nA, -40°C to 125°C". In battery-only sleep U_A is off with CE on VBAT+ through R_CE. computed: the sleep addition is about 0.86 µA typical (0.46 µA in `margay-power-path-decision.md` §6, plus 0.40 µA), still under about 1 % of the typical 5-minute deployment by that note's figures.
6. **#51: with AREF on its own 100 nF, the first ADC reading after each wake may read low.** verified: ATmega1284P DS40002070B §28 electrical tables: "RREF Reference Input Resistance, 32 kΩ typ"; §23.6.2 p250: "The first ADC conversion result after switching reference voltage source may be inaccurate, and the user is advised to discard this result." verified (firmware): `Margay::sleepNow()` clears ADEN, and `getBatVoltage()` writes `ADCSRA = 0b10000111` and calls `analogRead()` at once (Margay.cpp:357-365). computed: τ = 32 kΩ × 100 nF = 3.2 ms. Whether the AREF capacitor discharges while ADEN is 0 is not stated in the datasheet (UNVERIFIED). A firmware fix (one discarded conversion, or a short wait) goes with the board change.
7. **#70's series diode may exceed a coin cell's reverse-charge limit at +85 °C** (UNVERIFIED either way). verified: BAT43WS DS30100 Rev 15-2 p2: "Reverse Current 500 nA, VR = 25V" and "100 µA, VR = 25V, TJ = 100°C". The diode sees only VBAT minus the cell voltage (a few tenths of a volt), for which no hot figure is given. The only cell limit found is Energizer's CR1220 "Max Rev Charge: 1 microampere" (as quoted in `sources/2026-11-10-cr1220-cold-agent-report.md` S6; not re-read here). See Q2.
8. **#66, USB with no battery fitted: VBAT+ floats up to VSYS through U_B's leakage.** verified: LM66100 §6.5 p5, "OUT to IN Leakage Current (Current out of VIN)", 0.2 µA typ at 25 °C, 2.7 µA max at -40 to 85 °C, when off. VBAT+ then has only nanoamp loads (U8 off, Q1 gate, C12). Interpretation: U_A's CE (on VBAT+) then sits within millivolts of U_A's VIN, at the edge of its turn-off threshold (VOFF 0 to 80 mV), so at light load U_A may hand over to its own body diode (VFWD 0.1-1.1 V) and back. VSYS stays within a body-diode drop of USB, so nothing browns out. Firmware consequence: BAT_SENSE reads a phantom battery near the USB voltage when no pack is fitted. A bench item, not a fault.
9. **#9: PG reports the core regulator, not the SD card's.** verified (netlist): PG is U6 (TPS79733, core 3V3) pin 1; the SD card is on 3V3_AUX from U7. verified: TPS797 SLVS332J §6.5: "VIT PG trip threshold voltage, VOUT increasing, 90% typ", with no minimum, maximum or hysteresis given. A hardware PG-to-RESET cut-off would rest on an untoleranced threshold. The firmware check (Margay_Library#15) is not implemented: `PG` is defined (pin 18, PC2) and never read (grep of Margay_Library/src and NW_Logger/src).
10. **#66's USB-enumeration claim is wrong as drawn.** RESET# stays on 3V3_FTDI behind Q2 in #66's plan, so with no battery the FT231X is held in reset until the core 3V3 rises (0.2-0.4 s after attach, per #66's own figure). The board still enumerates, later (interpretation).
11. Smaller corrections, each in its issue's section: #50's Option B (10 Ω on 3V3OUT) does not meet FTDI's decoupling requirement; #48 cites a section the DS3231M datasheet does not have; #69's "8 MHz needs 2.7 V" is 2.4 V by the ATmega's Figure 28-1 rule (the decided 2.7 V BOD meets it either way); #64 cites Rev 5, and Rev 8 gives the same numbers; #70's "the coin cell supplies nothing" holds only once a fresh cell has sagged; the TPS22917's "always-on reverse current blocking" acts only above 0.5 A; TPS797's junction limit is 85 °C, which leaves no margin at +85 °C ambient on USB once #66 drops 5 V to 3.3 V across it.

## #66 Power path: two LM66100 ideal diodes, TPS22917 soft-start, VSYS bulk

**(1) Proposal.** Replace U9 (TPS2104) and U10 (TLV3691) with two LM66100 after TI's Figure 17: U_A from USB (CE to VBAT+ through 10 kΩ, ST pulled up through 10 kΩ), U_B from VBAT+ (CE from U_A's ST through 10 kΩ); both outputs form VSYS, which feeds U6, U7 and JP2 pin 1; two GRM31CR61A107MEA8L 100 µF on VSYS; a TPS22917 (ON tied to VUSB, 0.1 µF from CT to VIN, QOD open) ahead of U_A; C6 to 4.7 µF; LM66100QDCKRQ1 primary.

**(2) Datasheet requirements, and (3) whether the proposal meets them.**

| Part, requirement | Source | Value | Proposal | Meets |
|---|---|---|---|---|
| LM66100 VIN, absolute max | SLVSEZ8A §6.1 p4 | -6 to 6 V | USB ≤ 5.25 V; battery ≤ 5.5 V (README limit) | yes |
| LM66100 VIN, recommended | §6.3 p4 | 1.5-5.5 V | as above; fresh L91 pack 5.37-5.49 V (study) | yes, 0.01 V margin at the top |
| LM66100 VCE, recommended | §6.3 p4 | 0-5.5 V | U_A CE = VBAT+ ≤ 5.5 V; U_B CE ≤ VUSB_SS | yes |
| LM66100 ICE, absolute max | §6.1 p4 | -1 mA | 10 kΩ R_CE limits a reversed pack | yes |
| LM66100 IST, absolute max | §6.1 p4 | -1 mA | U_A ST sinks VUSB_SS/10 kΩ = 0.5 mA (computed) | yes |
| LM66100 VOL,ST | §6.5 p5 | 0.1 V max at 1 mA | U_B CE ≤ 0.1 V + 10 kΩ × 300 nA = 0.103 V (computed) | yes |
| LM66100 TJ | §6.1 p4 | -40 to 125 °C | -40 to +85 °C ambient | yes |
| LM66100 CIN | §10 p13 | "1 µF is sufficient" in most cases | U_B: C12 1 µF on VBAT+; U_A: VUSB_SS has no capacitor in the plan | see (4) |
| LM66100 tON | §6.6 p5 | 27 µs (5 V), 40 µs (3.6 V), typical at 25 °C only, no maximum | C_SYS sized on 44 µs from Figure 8 by eye | no guaranteed bound exists |
| TPS22917 VIN, ON, VOUT absolute max | SLVSDW8B §7.1 p5 | -0.3 to 6 V | ≤ 5.25 V | yes |
| TPS22917 ON | Table 6-1 p4 | "Do not leave floating" | tied to VUSB | yes |
| TPS22917 CT capacitor | Table 6-1 p4, §9.3.2 p15 | "Connect capacitor from this pin to VIN" | 0.1 µF to VIN | yes |
| TPS22917 CT voltage rating | §7.3 p5 | at least 7 V | GCM155R71C104KA55D, 16 V | yes |
| TPS22917 slew | §7.6 p7 | 2300 (mV/µs)·pF, 4 µs/pF, 1.8 µs/pF at 5 V, CT ≥ 100 pF, 25 °C typical | 0.023 V/ms, 400 ms on, 180 ms rise (computed) | yes; typical constants only |
| TPS22917 CIN | §11 p19 | 1 µF "sufficient" in most cases | C6 4.7 µF plus C5 0.1 µF | yes |
| TPS7A05 VIN | SBVS254D §6.3 p6 | 1.4-5.5 V; absolute max 6.0 V (§6.1) | VSYS ≤ 5.5 V | yes |
| TPS7A05 VIN floor at 200 mA | §6.5 p8 | dropout 212 mV max, IOUT 200 mA, TJ -40 to 85 °C, VOUT 3.3 V | VSYS ≥ 3.512 V through the handover | the SPICE agent's question |
| TPS797 VIN | SLVS332J §6.3 p4 | 1.8-5.5 V; absolute max 6 V (§6.1) | VSYS | yes |
| TPS797 TJ | §6.1, §6.3 p4 | -40 to 85 °C, absolute max and recommended | up to +85 °C ambient | no margin at +85 °C |
| MIC94090 (U11) VIN | DS20006706B p2 | +1.7 to +5.5 V; absolute max +6 V | JP2 pin 1 to VSYS | yes |
| GRM31CR61A107MEA8L | from `margay-power-path-decision.md` §6 (Murata data) | 10 V, X5R | 5.5 V | UNVERIFIED here (Murata sheet not fetched) |

Net-by-net (verified, netlist): the schematic does not yet carry #66. U6's VIN is on VBAT+ today (U6.4), not VMAIN as #66's problem text implies for the core; VBAT+ joins C12, J3.4, Q1 gate, U6.4, U8.A2. Q1 is a low-side N-channel (source GND, drain VBAT-, gate VBAT+), so "VBAT+ (after Q1)" is the battery's positive terminal itself. U8 (VIN VBAT+, VOUT VBAT_SW to R22 and U9 IN1) stays, as the plan says.

Checks of the circuit's states, from the datasheet limits (computed, interpretation where marked):
- Battery only, at insertion: VUSB_SS is at 0 V, so U_B's CE is pulled low through R_PU and R_CE and U_B turns on. U_A is off (CE = VBAT+ far above its VIN).
- Battery only, in sleep: U_A leaks 0.2 µA typical (2.7 µA max at 85 °C) from VSYS out of its VIN into VUSB_SS. Interpretation: VUSB_SS cannot rise far, because once U_A's VIN reaches its operating range U_A drives ST low (it is disabled) and R_PU sinks VUSB_SS/10 kΩ. U_B's CE therefore stays near 0 V and U_B stays firmly on. The TPS22917, disabled, leaks up to 1 µA out of its VIN (§7.5 p6, IIN,RCB) into VUSB and R21; this current is supplied by U_A's leakage and adds nothing to the battery current.
- USB present, battery present: U_A's turn-on threshold (CE at least 80 mV below VIN) matches U_B's worst-case turn-off threshold (CE at most 80 mV above VIN), so at the extremes both conduct briefly during the ramp. That is ORing and harmless.
- USB unplug: U_A stays on while VUSB_SS is above VBAT+, so VSYS and VUSB_SS fall together into VUSB's loads (D1 and the FT231X, R21) until they reach the battery. Then U_A turns off, ST pulls U_B's CE low, U_B turns on. The TPS22917's reverse current blocking plays no part: it acts only "when the reverse current threshold (IRCB) is exceeded" (§9.4 p16), 0.5 A typical, 1 A maximum (§7.5 p6). The issue's "always-on reverse current blocking" should read that way.
- USB present, no battery: finding 8 above.

**(4) What it changes elsewhere.**
- Sleep current: +0.86 µA typical (finding 5). Worst case at 85 °C, from datasheet maxima: U_A leakage 2.7 + U_A CE 0.61 + U_B IQ 0.3 + U7 shutdown 0.3 (25 °C maximum; none given hot) + U11 1.0 = 4.9 µA (computed).
- #50 becomes mandatory on the same board (finding 3).
- The FT231X enumerates only once the core 3V3 is up when no battery is fitted, because RESET# sits on 3V3_FTDI behind Q2 (finding 10). FT_000565 §4 p13: "RESET# can be tied to VCCIO."
- U_A's VIN node (VUSB_SS) has no capacitor in the plan. TI asks for 1 µF on the input "in most situations" (SLVSEZ8A §10 p13). Interpretation: the TPS22917's output is the source here, and a capacitor on VUSB_SS sits behind the soft-start, so it costs nothing against USB's 10 µF. A proposal: 1 µF on VUSB_SS at U_A.
- Firmware: a phantom BAT_SENSE reading on USB with no pack (finding 8).
- Board area: the room study covers it (#85, v4 outline).

**(5) Open questions.** Q5 (VUSB_SS capacitor), Q6 (VBAT+ with no pack).

## #70 Clock on main power, coin cell as a cold-proof backup

**(1) Proposal.** Keep D4 (BAT43WS, 3V3 to VBAT); add a BAT43WS and 1 kΩ in series from BT1+ to VBAT; add a GRM31CR61A107MEA8L 100 µF at VBAT; keep C19 0.1 µF at the pin; remove C20.

**(2) and (3).**

| Requirement | Source | Value | Proposal | Meets |
|---|---|---|---|---|
| VBAT recommended | DS3231M 19-5312 Rev 5 p2 | 2.3-5.5 V | 3V3 (3.17-3.43 V, TPS79733 ±4 %, SLVS332J §6.5) less D4's drop | yes |
| VBAT decoupling | Pin description p7 | "When using the device with the VBAT input as the primary power source, this pin should be decoupled using a 0.1µF to 1.0µF low-leakage capacitor. When using the device with the VBAT input as the backup power source, the capacitor is not required." | C19 0.1 µF plus 100 µF | outside the stated range; VBAT is the clock's supply in every sleep, so the primary-source sentence applies (interpretation) |
| Reverse charging | Pin description p7 | "The device is UL recognized to ensure against reverse charging when used with a primary lithium battery." | an external path (D4) now exists, so the protection must be external | yes once the series diode and 1 kΩ are fitted; no today (finding 1) |
| VCC to VBAT handover | Table 1 p9, "Power-Supply Configurations" p9 | VCC used when VCC > VPF; VBAT when VCC < VPF and VCC < VBAT | VCC on 3V3_AUX, unchanged | yes |
| tVCCF | p3 | 300 µs min, VPFMAX to VPFMIN | unchanged, 56 µs computed | no (finding 2) |
| BAT43WS VF | DS30100 Rev 15-2 p2 | 0.26-0.33 V at 2 mA, 25 °C | microamp currents | yes (lower at µA) |
| BAT43WS reverse current | p2 | 500 nA at 25 V, 25 °C; 100 µA at 25 V, 100 °C | a few tenths of a volt reverse | UNVERIFIED at +85 °C (finding 7) |
| BAT43WS temperature | p2 | -55 to +125 °C | -40 to +85 °C | yes |
| VBAT leakage of the clock | p3 | IBATLKG 25 nA typ, 100 nA max | | yes |

Net-by-net (verified, netlist): `Net-(BT1-+)` holds BT1+, C19, C20, D4 cathode and RTC1.6 today; the series parts do not exist yet.

The issue's "while a pack is connected, VBAT sits near 3.1 V and the coin cell supplies nothing": both paths use the same diode type, so whichever source is higher carries the clock. A fresh cell's open-circuit voltage runs "between 3.10-3.40 V" (Renata FAQ, as quoted in the CR1220 report, not re-read here) and the core 3V3 can be as low as 3.17 V (TPS79733 -4 %). Interpretation: a fresh cell can share the clock's 2-3 µA until it sags to its loaded plateau (about 3.06 V at 2.5 µA by that report's table), after which the main supply takes all of it. The cost is negligible; the sentence should say "nearly nothing".

**(4) Elsewhere.** With #66 the core 3V3 is always up while any source is present, so D4 always feeds VBAT then. During an MCU reset (#73) 3V3_AUX goes off and the clock runs on VBAT from 3V3 through D4, not from the cell. The capacitor's leakage is drawn from the cell only while the pack is out (the issue's bench item stands). Board area: the room study.

**(5) Questions.** Q1 (tVCCF), Q2 (series diode and the cell's reverse-charge limit).

## #71 U7 enable: 10 kΩ and 0.1 µF RC

**(1) Proposal.** 10 kΩ from PC6 (3V3_AUX_CTRL) to U7 EN, 0.1 µF from EN to ground, beside U7, to slow EN's fall below 15 °C.

**(2) and (3).**

| Requirement | Source | Value | Proposal (with #73's 100 kΩ fitted) | Meets |
|---|---|---|---|---|
| EN ramp-down time below 15 °C | SBVS254D §8.1.3 p22 | "The minimum ramp-down time for the EN pin is 100 µs." | 3.0 to 0.4 V in 1.83 ms; 0.9 to 0.4 V in 0.74 ms (computed, τ = 0.91 ms) | yes, by either reading of "ramp-down time" |
| IN ramp-down time below 15 °C | §8.1.3 p22 | "The minimum ramp-down time for the IN pin is 10 ms." | with #66, VIN is VSYS, live in sleep | yes (interpretation: also at pack removal, since 200 µF on VSYS at microamp sleep load falls over far more than 10 ms) |
| VEN(HI) | §6.5 p8 | 0.9 V min | 3.0 V (10 k/100 k divider of 3.3 V) | yes |
| VEN(LO) | §6.5 p8 | 0.4 V max | PC6 low: 0 V through 10 kΩ | yes |
| EN absolute max | §6.1 p6 | -0.3 V to VIN + 0.3 V | EN ≤ 3V3 ≤ VSYS with #66 | yes |
| VEN recommended | §6.3 p6; pin table p5 | 0 to VIN; "VEN must not exceed VIN" | same | yes with #66 (on v3.0, `powerAux(ON)` raised EN before U8 brought VMAIN up) |
| Start-up time | §6.6 p9 | tSTR 1.5 typ, 2.8 max ms (1.8 V output) | EN reaches 0.9 V in 0.32 ms, then the firmware's 6 ms `delay(6)` in `turnOnSDcard()` | yes |
| IEN | §6.5 p8 | 10 nA typ at VEN = VIN = 5.5 V, no maximum | 0.1 mV across 10 kΩ | yes |

Net-by-net (verified): 3V3_AUX_CTRL joins only U1.25 (PC6) and U7.3 (EN); the RC is not drawn yet. Both values are BoM lines today (ERJ-2RKF1002X, GCM155R71C104KA55D). JTAG is off on the Margay board definition (`NW1284p.bootloader.high_fuses=0xDE`, JTAGEN bit 6 = 1, unprogrammed), so no JTAG function sits on Port C (PC2-PC5 carry PG, VBAT_SW_CTRL, an LED, SDA_CTRL).

**(4) Elsewhere.** The RC does not change 3V3_AUX's own fall: once EN crosses the threshold, U7's 120 Ω discharge acts (§7.3.2), so the tVCCF violation (finding 2) stands. PC6 peak current 0.33 mA, then 30 µA while on (computed). No firmware change.

**(5) Questions.** None beyond Q1.

## #73 U7 EN pull-down

**(1) Proposal.** A resistor from EN to ground beside #71's capacitor, 100 kΩ (as Okapi #53) or 1 MΩ, so EN is defined while PC6 is an input during reset and the bootloader.

**(2) and (3).** verified: TPS7A05 §6.5 p8 gives IEN only as "10 nA" typical, no maximum; the 120 Ω row is "Pulldown resistor, VIN = 3.3 V, P version only", the output discharge (§7.3.2); §7.3.5: "A voltage less than the EN pin logic low voltage on the enable pin disables all internal circuits", and nothing on a floating EN. verified: ATmega1284P DS40002070B §2.3.5: "The Port C pins are tri-stated when a reset condition becomes active, even if the clock is not running." computed with 100 kΩ: EN high 3.0 V (≥ 0.9 V); after PC6 lets go, 3.0 to 0.4 V in 20.1 ms (the issue's 21 ms starts from 3.3 V); 30 µA from PC6 while on. The slow fall also meets §8.1.3's 100 µs. All of the issue's statements check, with that rounding.

Net-by-net: not drawn yet (3V3_AUX_CTRL has two nodes).

**(4) Elsewhere.** With #70, a reset in mid-wake turns 3V3_AUX off and the clock rides VBAT from the main supply. NW-Sim's "rail off at power-up" assumption becomes true by design. Sleep current unchanged (PC6 is driven low in sleep by `powerAux(OFF)`).

**(5) Question.** Q3 (100 kΩ or 1 MΩ, a value choice).

## #9 PG as a cut-off for SD writes

**(1) Proposal.** Use U6's PG to stop SD writes below the cut-off, in hardware (PG to RESET) or in firmware; the issue is now labeled firmware, with Margay_Library#15.

**(2) Requirements.** verified, TPS797 SLVS332J §6.5: PG is open-drain, needs a pull-up (pin table); "VIT PG trip threshold voltage, VOUT increasing, 90 %" typical only; "VImin(PG) minimum input voltage for valid PG 1.2 V"; VOL(PG) 0.225 V max at 30 µA; leakage 0.1 nA typ. The revision history notes the minimum and maximum of the trip threshold were deleted (SLVS332J changes list). Figure 1: a hysteresis exists (VIT+ to VIT-), with no value.

**(3) Against the schematic.** verified: PG joins U6.1, R20 (10 kΩ to 3V3) and U1.21 (PC2, D18 in Margay.cpp). PG reports the core 3V3. The SD card (J1.4 VDD) is on 3V3_AUX from U7. Interpretation: with #66 both regulators sit on VSYS; U7 carries the SD write current and reaches dropout first, so PG trips with the SD rail at or a little below the core's 2.97 V typical, which is above the 2.7 V card minimum Bobby cites. That ordering rests on typical figures only.

Hardware PG-to-RESET: PG has no toleranced threshold and no specified hysteresis, and RESET already has the 2.7 V brown-out (decided C13; ATmega BODLEVEL 101 is 2.5-2.9 V, DS40002070B p331). Interpretation: Bobby's reset-loop concern stands, and the firmware check is the better fit. The firmware check is not in the code: `PG` is assigned and never read (grep).

**(4) Elsewhere.** R20 draws 0.33 mA while PG is low, that is, continuously once a pack is nearly flat (computed). No board change if firmware-only.

**(5) Question.** Q7.

## #50 3V3_FTDI has two drivers

**(1) Proposal.** Option A: remove Q2, 3V3OUT sole source of 3V3_FTDI. Option B: keep Q2, 10 Ω in series with 3V3OUT. (#66's own plan: 3V3OUT leaves 3V3_FTDI with its own capacitor; VCCIO and RESET# stay behind Q2.)

**(2) Requirements**, FT231X FT_000565 v1.6:
- Table 3.1 p6: 3V3OUT "3V3 output at 50mA. May be used to power VCCIO. When VCC is 3V3; pin 10 is an input pin and should be connected to pin 12." and "If VCC is 3V3 then 3V3OUT must also be driven with 3V3 input".
- §4 p11: the regulator "requires an external decoupling capacitor to be attached to the 3V3OUT regulator output pin"; its main function is to power the USB transceiver and the reset generator; up to 50 mA for external circuitry.
- §5.3 p14: VCC 2.97-5.5 V; VCCIO 1.62-3.63 V; 3V3 regulator output 2.97-3.3-3.63 V. Table 5.1: VCCIO absolute max -0.3 to +4.0 V.
- §4 p13: "RESET# can be tied to VCCIO."
- No sequencing rule between VCC and VCCIO was found (grep for sequence, power up, before, must be).

**(3) Against the schematic.** verified (netlist): 3V3_FTDI = C9, Q2 drain, U10 IN+, U2 pins 10, 11, 20. U2 VCC (pin 12) is on `Net-(U2-VCC)` = C5 and D1 cathode (VUSB through a BAT43WS), so VCC is about 5 V less D1's drop, and 3V3OUT is an output. The issue's premise holds: two regulator outputs share a node while USB is present. The issue's consequence ("one will source and the other will sink current") is not in either datasheet. Interpretation: neither LDO is specified to sink, so the higher one carries the node's load, which on a battery-less v3.0 is the whole core.
- Option A meets FTDI's bus-powered use (VCCIO from 3V3OUT) and removes Q2, Q3 and R19 with it (Q3's drain and R19 serve only Q2's gate, verified). It also ends the FTDI-to-core path #66 needs ended.
- Option B does not meet §4's decoupling requirement as written (a capacitor at the pin), and a 10 Ω resistor between two 3.3 V regulators does not stop current: the tolerance spread (TPS79733 3.17-3.43 V, FT231X 2.97-3.63 V) allows up to 0.46 V across it, 46 mA (computed), near the FT231X's 50 mA.
- #66's version (3V3OUT on its own capacitor, VCCIO and RESET# behind Q2) meets every requirement above; its cost is the later enumeration (finding 10).

**(4) Elsewhere.** Either way, the FT231X is unpowered on battery. In sleep the firmware sets D8/D9 (PD0/PD1, the FT231X's serial lines through R7/R9) to inputs (`turnOffSDcard()`, Margay.cpp), so no back-powering in sleep; while awake on battery, TX idles high into the unpowered FT231X through 330 Ω (a signal question for check 3b).

**(5) Question.** Q4.

## #48 Pull-up on RTC_INT

**(1) Proposal.** 10 kΩ 0402 from RTC_INT to 3V3, at the ATmega end.

**(2) and (3).** verified, DS3231M 19-5312 pin description p7: INT/SQW "This open-drain pin requires an external pullup resistor connected to a supply at 5.5V or less." Absolute maximum: any pin -0.3 to +6.0 V relative to GND, with no relation to VCC (p2), so a pull-up to 3V3 while VCC (3V3_AUX) is off is allowed. VOL 0.4 V max at 3 mA (p3): 0.33 mA through 10 kΩ is inside it. ATmega1284P RPU 20-50 kΩ (DS40002070B electrical table), not "~50 kΩ typ" as the issue says. The issue's "Section 9.1" does not exist in the Maxim datasheet; the requirement is in the pin description. Net-by-net (verified): RTC_INT joins only RTC1.3 and U1.42 (PB2); not drawn yet. 3V3 is always on in sleep, so the corrected destination (3V3, not 3V3_AUX) is right.

Battery-backed alarms: whether INT/SQW asserts on VBAT with BBSQW = 0 is settled in `sources/2026-11-10-ds3231m-bbsqw-agent-report.md` (only revision A1 needs BBSQW = 1, by Maxim's errata 19-5311); that report recommends setting BBSQW in every control write. Not re-checked here.

**(4) Elsewhere.** While the alarm holds INT low (until the firmware clears A1F/A2F), 0.33 mA flows through 10 kΩ (computed), on top of the internal pull-up. Interpretation: harmless in normal operation, since the flag is cleared at each wake.

**(5) Question.** Q8 (value).

## #61 TPL5010 WAKE to PA7, R10 57.6 kΩ

**(1) Proposal.** WAKE (U3 pin 5) to PA7 (PCINT7) as `WD_WAKE`; R10 130 kΩ to 57.6 kΩ for a 10-minute heartbeat; firmware answers the heartbeat.

**(2) and (3).** verified, TPL5010 SNAS651A:
- §7.3 p5: VDD 1.8-5.5 V, -40 to 105 °C; U3 VDD on 3V3.
- Pin table p4: WAKE is an output, "Digital pulsed signal to wake up the µC"; §7.5 p6: VOH VDD - 0.3 V at 100 µA, tWAKE 20 ms. PA7 on the same 3V3, so levels match; at MCU reset PA7 is tri-stated (§2.3.3), and WAKE is a driven output, so there is no conflict.
- §8.3.1 p9: "The WAKE pulse is sent out from the TPL5010 when the programmed time interval starts (except at the beginning of the first cycle or if in the previous interval the DONE has not been received)." §8.3.2: "The DONE signal resets the counter of the watchdog only." Interpretation: interval boundaries are fixed by the timer, not restarted by DONE, which supports #61's "one to two periods" reading.
- §8.5.1 p10: REXT 500 Ω to 170 kΩ, "At least a 1% precision resistance is recommended", read once after POR. Equation 1 with set 4 (Table 1): 57.6 kΩ gives 603.9 s (computed; Table 3 lists 57.44 kΩ for 10 min); 1 % and ±0.6 % setting accuracy give 586-622 s, as the issue says; with the ±400 ppm/°C maximum, 571-638 s (finding 4).
- §8.3.3 p10: RSTn "100 KΩ is recommended to minimize current"; RESET has R2 10 kΩ, which works and costs current only during a reset.
- ATmega1284P §2.3.3 and the sleep chapter: a pin-change interrupt wakes from power-down (DS40002070B, "an external interrupt on INT2:0, or a pin change interrupt can wake up the MCU"). No firmware writes DIDR0 (grep), so PA7's digital input stays enabled.

Net-by-net (verified): `WD_WAKE` = U1.30 (PA7) and U3.5; R10 57.6 kΩ ERJ-3EKF5762V on `Net-(U3-DELAY)`. The hardware half is in the schematic. The firmware half is not: `ISR(PCINT0_vect)` handling and PCMSK for PA7 are absent (grep shows only LogInt's PCINT setup in NW_Logger.cpp:136-138).

The same drift applies to v3.0's 3853 s floor (Margay.cpp): computed, 3943 s nominal at 130 kΩ less 1 %, 0.6 % and 2.6 % is about 3754 s, still above the 3600 s grid plus a cycle.

**(4) Elsewhere.** Firmware as #61 lists, with the 571 s bound. Heartbeat energy is an estimate in the issue (bench item stands).

**(5) Questions.** None.

## #69 Cold clock failures (bench test and diagnosis)

**(1)** The issue diagnoses the cold resets and points at #70 (clock on main power), #71 (EN rule) and #66 as the fix; it proposes bench tests.

**(2) and (3).** The datasheet statements it relies on check: TPS7A05 §8.1.3 (10 ms on IN, 100 µs on EN, up to 130 ms delay), verified above; DS3231M conversions "once every 10s" on VBAT and 575 µA conversion current (19-5312 p3, p9), verified; time registers reset to 01/01/00 "On the first application of VCC power" (p9), verified. One correction: "at 8 MHz the ATmega needs 2.7 V". DS40002070B §28.2: "the maximum frequency vs. VCC curve is linear between 1.8V < VCC < 2.7V", with 4 MHz at 1.8 V and 10 MHz at 2.7 V (Speed Grades, p1), so 8 MHz needs 2.4 V (computed). The decided 2.7 V brown-out (BODLEVEL 101, 2.5-2.9 V, p331) covers it; the old 1.8 V level (1.7-2.0 V) did not.

The diagnosis does not list the tVCCF violation among the fixes, though the adjudication found it (finding 2).

**(4), (5).** Q1.

## #51 AREF on its own capacitor

**(1) Proposal** (Andy's comment, 2026-11-12): cut AREF (U1 pin 29) from 3V3 and give it a 100 nF GCM155R71C104KA55D to ground; AVCC filtering stays a v4 question.

**(2) and (3).** verified, DS40002070B §23.6.2 p250: "If the user has a fixed voltage source connected to the AREF pin, the user may not use the other reference voltage options in the application, as they will be shorted to the external voltage." REFS = 01 is "AVCC with external capacitor at AREF pin" (ADMUX table). AVCC "must not differ more than ±0.3V from VCC" (ADC chapter); AVCC stays on 3V3. verified (board core): `DEFAULT` is 1 for the ATmega1284P (`Arduino_Boards/NorthernWidgetAVR/cores/MightyCore/Arduino.h:76`) and `ADMUX = (analog_reference << 6)`, so `analogRead()` uses REFS = 01 and the firmware does not need to change its reference; no `analogReference()` call exists in Margay_Library or NW_Logger. Net-by-net: U1.27 and U1.29 both on 3V3 today, with C4 0.1 µF and C14 1 µF on the same net (the comment's correction 5 checks).

**(4) Elsewhere.** Finding 6: discard the first conversion after each wake. Note also, in the same firmware: `getBatVoltage()` computes a VREF correction and does not apply it (as the comment says; not re-read).

**(5) Question.** Q9.

## #64 MAX6070 A grade

**(1)** Optional future change of U13 from MAX6070BAUT18+T to MAX6070AAUT18+T, same footprint.

**(2) and (3).** verified against MAX6070/MAX6071 19-6355 **Rev 8** (8/18) (the issue cites Rev 5), Electrical Characteristics, MAX607__AUT18 p3: accuracy ±0.04 % (A), ±0.08 % (B) at 25 °C; drift 1.5 typ / 6 max (A), 2.0 / 8 ppm/°C (B); long-term stability 35 ppm per 1000 h and thermal hysteresis 85 ppm, not graded. The issue's table is right. Operating requirements met as wired today (netlist): VIN and EN on 3V3_AUX, 2.7-5.5 V required (p3), EN high at VIN (VIH 0.7 × VIN); C17 0.1 µF on FILT; C18 0.1 µF on the output, inside the "Capacitive-Load Stability Range 0.1 to 10 µF" (p3); VREF also goes to J3 pin 6, so a user's cable or capacitor on the REF terminal must keep the total under 10 µF and the load under ±10 mA. Turn-on settling to 0.01 % is 6 ms typical (MAX6070, CFILTER and COUT 0.1 µF), the same as the firmware's 6 ms settle; interpretation: fine for the 10-bit reading. Cost not re-checked.

**(4), (5).** No board change; none.

## #84 v3.0.0 rework and release

**(1)** Rework one 2023 board (U13 to MAX6070BAUT18+T, R19 to 100 kΩ), bench it, tag v3.0.0 on 76849ad.

**(2) and (3).** R19 is Q2's gate pull-up to 3V3, pulled down by Q3 while USB is present (KiCad netlist: `Net-(Q2-G)` = Q2.1, Q3.3, R19.2; R19.1 on 3V3). With 100 kΩ, 33 µA on USB (computed), as the bench step says. DMP3099L (DS40182 Rev 1-2): VGS(TH) -1.0 to -2.1 V, so -3.3 V turns Q2 on and 0 V holds it off. U13's requirements are in #64 above. The KiCad v3.1 schematic carries R19 = 10 kΩ, deliberately (d76c9bb, Andy 2026-11-04: 0.33 mA on USB only); this does not touch the Eagle v3.0 rework.

**(4), (5).** None.

## Interactions between the changes

- #66 with #50: hard dependency (finding 3).
- #66 with #70: the core 3V3 is up whenever USB or a pack is present, so D4 always feeds VBAT then, and the coin cell serves only with both absent.
- #66 with #71: VSYS live in sleep meets TPS7A05's IN ramp rule, so only the EN rule needs the RC; #66 also removes v3.0's EN-before-VIN order.
- #71 with #73: the 10 kΩ/100 kΩ divider puts EN at 3.0 V and keeps both edges inside the datasheet (computed above).
- #73 with #70: an MCU reset turns 3V3_AUX off and the clock rides VBAT from the main supply.
- #48 with #66: the pull-up's rail (3V3) is always live once #66 is in.
- #70, #71, #73 with finding 2: none of them changes 3V3_AUX's fall through VPF.
- #66 with #9: PG still reports the core regulator only; both regulators now share VSYS.

## Questions for Andy

- **Q1. tVCCF (finding 2).** Three ways to meet DS3231M's 300 µs, each a proposal: (a) run the clock from VBAT only, VCC to ground, the datasheet's Figure 5 configuration ("VBAT only, with the VCC input grounded", p9); with #70 VBAT is fed from the main supply, so the clock never hands over at all. Its costs: I2C current from VBAT while awake (IBATA 70 µA max at 3.63 V, p3), conversions every 10 s, the RST pin disabled (unused on Margay), and BBSQW = 1 needed for alarms (the BBSQW report); the I2C input thresholds are specified relative to VCC (VIH 0.7 × VCC, p2), so this configuration's logic levels are not tabulated (UNVERIFIED how Maxim specifies them). (b) U7 without the active discharge (TPS7A0533DBVR, non-P). (c) Accept it, with #70 making the handover stiff. Which?
- **Q2. #70's series diode.** Which CR1220 maker do you buy, so the reverse-charge limit can be read from its own sheet? A lower-leakage diode is possible if the limit is 1 µA at 85 °C.
- **Q3. #73's value**: 100 kΩ (20 ms defined-off, 30 µA while awake) or 1 MΩ (0.2 s, 3 µA)?
- **Q4. #50's form**: #66's version (Q2 kept, 3V3OUT on its own capacitor, later enumeration) or Option A (Q2, Q3 and R19 removed, VCCIO from 3V3OUT)?
- **Q5. #66: a 1 µF on VUSB_SS** at U_A's input, as TI's §10 asks (a proposal)?
- **Q6. #66 with no pack**: accept VBAT+ floating up through U_B's leakage (the phantom battery reading, U_A near its threshold), or handle it in firmware? A resistor to ground on VBAT+ would cost battery current, so I do not propose one.
- **Q7. #9**: firmware only (Margay_Library#15), and close the hardware half?
- **Q8. #48's value**: 10 kΩ as filed, or larger to cut the current while the alarm is asserted (the rise time is not a constraint for an interrupt)?
- **Q9. #51**: add the discarded first conversion to `getBatVoltage()` with the board change?

## Sources checked

- Netlist: `kicad-cli sch export netlist --format kicadsexpr Project-Margay/Hardware/KiCAD/Margay.kicad_sch` at 74eb104, one line per net in scratchpad `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/3a/nets.txt`; BoM by `kicad-cli sch export bom` in `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/3a/bom.csv`.
- Issues read: #66, #70, #71, #73, #9, #50, #48, #61, #69, #51, #64, #84 (bodies and comments, 2026-12-10).
- TI datasheets downloaded (ti.com/lit/ds/symlink/<part>.pdf) to `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets`: LM66100 SLVSEZ8A; LM66100-Q1 SLVSGD6A; TPS22917 SLVSDW8B; TPS7A05 SBVS254D; TPS797 SLVS332J; TPL5010 SNAS651A; TPS22916 SLVSDO5F; TPS2116 SLVSFG1A.
- Local: DS3231M 19-5312 and errata 19-5311 (okapi-hardware-audit/sources); FT231X v1.6 (sourcing-brands).
- LM66100 SLVSEZ8A: §6.1 p4, §6.3 p4, §6.5 p5, §6.6 p5-6, §8.1 p8, §9.2.2 p11, §10 p13, ordering addendum (op temp).
- TPS22917 SLVSDW8B: Table 6-1 p4, §7.1 p5, §7.3 p5, §7.5 p6, §7.6 p7, §9.3.1-9.4 p15-16, Table 9-2 p16, §10.2.2.1 p18, §11 p19.
- TPS7A05 SBVS254D: pin table p5, §6.1 p6, §6.3 p6, §6.5 p7-8, §6.6 p9, §7.3.2 and §7.3.5, §8.1.3 p22-23.
- TPS797 SLVS332J: §6.1 p4, §6.3 p4, §6.5 (PG rows), Figure 1 (PG timing).
- FT231X FT_000565 v1.6: Table 3.1 p6, §4 (3V3OUT LDO, reset generator) p11-13, Table 5.1 and §5.3 p14, §6.2 Figure 6.2.

## Working notes (confirmed facts, appended as found)

- verified (netlist): U6 TPS79733 VIN is on VBAT+ (U6.4), not VMAIN; U7 TPS7A05 VIN on VMAIN (U7.1); 3V3_AUX_CTRL joins only U1.25 (PC6) and U7.3 (EN); Net-(BT1-+) joins BT1+, C19, C20, D4 cathode and RTC1.6 (VBAT); RTC_INT joins only RTC1.3 and U1.42 (PB2); WD_WAKE (U3.5 to U1.30 PA7) is already drawn; U1.27 AVCC and U1.29 AREF both on 3V3; 3V3_FTDI joins C9, Q2 drain, U10 IN+, U2 3V3OUT (pin 10), RESET# (pin 11), VCCIO (pin 20); R19 (10 kΩ, ERJ-2RKF1002X) from 3V3 to Q2 gate, Q3 drain on the same gate net; PG (U6.1) to U1.21 PC2 with R20 to 3V3; U13 MAX6070 VIN and EN on 3V3_AUX.
- verified (LM66100 SLVSEZ8A §6.5 p5): CE leakage 400 nA typ, 610 nA max into CE when VCE > VIN + 80 mV (device off), -40 to 125 °C. In battery-only sleep U_A is off with CE on VBAT+ through R_CE, so this current comes from the battery. The sleep budget in margay-power-path-decision.md §6 (0.46 µA) does not count it.
- verified (TPS22917 SLVSDW8B §7.5 p6, §9.4 p16): reverse current blocking acts only when the device is enabled and reverse current exceeds IRCB, 0.5 A typ, 1 A max. It is not a diode for small currents. The LM66100 U_A does the blocking in #66, so nothing depends on it.
- verified (TPS22917 Table 6-1 p4, §9.3.2 p15): CT capacitor goes to VIN, as #66 draws it. C_CT voltage rating at least 7 V (§7.3). SR_ON 2300 (mV/µs)·pF and tON 4 µs/pF, tR 1.8 µs/pF at VIN 5 V, CT ≥ 100 pF, 25 °C typical only (§7.6 p7): 0.1 µF gives 0.023 V/ms, 400 ms turn-on, 180 ms rise, as the issue says.
- DS3231M 19-5312 Rev 5 (7/13): absolute max p2, recommended p2, DC and AC tables p2-3 (VPF, IBATT, IBATTC, tVCCF), pin description p7, power-supply configurations and Table 1 p9, control register (BBSQW) p13-14. Text at `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/3a/ds3231m.txt`.
- BAT43WS: Diodes Inc. DS30100 Rev 15-2 (2022), https://www.diodes.com/assets/Datasheets/ds30100.pdf, saved as `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/3a-bat43ws-ds30100.pdf`. Dead end: `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/bat43ws.pdf` (another agent's download) is an HTML page, not a PDF.
- ATmega1284P DS40002070B: used the copy another agent downloaded, `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/3b-atmega1284p.txt`: Speed Grades p1, §2.3.3 and §2.3.5 (port reset state), §23.6.2 p250 (AREF), ADMUX table, BOD table p331, §28.2 (speed vs VCC), RPU and RREF rows, Table 27-4 (fuse high byte).
- TPL5010 SNAS651A: pin functions p4, §7.3 p5, §7.5 p6, §8.3.1-8.3.3 p9-10, §8.5.1 p10, Equation 1 and Table 1 p12-13, Table 3.
- MAX6070/MAX6071 19-6355 Rev 8 (8/18): `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/max6070.pdf` (downloaded by another agent; my text at `/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/3a-max6070.txt`), MAX607__AUT18 tables p3. Dead ends: analog.com MAX6070-MAX6071.pdf timed out three times (curl HTTP/2 and HTTP/1.1, 40-60 s); datasheets.maximintegrated.com no response.
- MIC94090 DS20006706B p2 (`/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/datasheets/mic94090.pdf`); DMP3099L DS40182 Rev 1-2; 2N7002W Rev 7 (Q3 threshold).
- Not fetched: Murata GRM31CR61A107MEA8L sheet (values taken from margay-power-path-decision.md, marked UNVERIFIED); CR1220 makers' sheets (taken from the 2026-11-10 CR1220 report, marked as quoted).
- Firmware read: Margay_Library 63bbec9 `src/Margay.cpp` (pin map lines 30-60, `powerAux`, `powerOB`, `turnOffSDcard`, `turnOnSDcard`, `getBatVoltage`, ADCSRA writes), `src/Margay.h`; NW_Logger 000ffce `src/NW_Logger.cpp` (`attachLoggerInterrupts`, lines 115-140); Arduino_Boards `NorthernWidgetAVR/cores/MightyCore/Arduino.h` (DEFAULT = 1), `wiring_analog.c` (ADMUX), `boards.txt` (NW1284p high fuse 0xDE). Greps: no `digitalRead(PG`, no `analogReference`, no `DIDR0`, no `ASSR`.
- Studies read: `okapi-hardware-audit/margay-power-path-lm66100.md`, `margay-power-path-decision.md`, `DECISIONS.md` (Margay rows C4-C13), `sources/2026-11-10-ds3231m-bbsqw-agent-report.md`, `sources/2026-11-10-cr1220-cold-agent-report.md` (S6, S12, §3), grep of `sources/2026-11-10-jonas-cold-*` for tVCCF. Not re-read: `margay-vmain-switchover.md`, `margay-rtc-cold.md` (grepped only), `margay-v3.1-room-study.md`, `margay-v4-board-size.md` (placement, not datasheet questions).
- Project-Margay git: `git log -S R19` and d76c9bb (R19 10 kΩ in KiCad, deliberate).
