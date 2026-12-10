# Check 2: SPICE simulation of the proposed Margay v4 power path

Status: COMPLETE (2026-12-10), with two exceptions: case 5b (USB attach with no battery) did not converge, and the plots were made afterwards by the coordinator (`python3 plots.py`; the plug-in plot uses the behavioral LM66100, since TI's model does not converge there). The per-run ngspice logs and waveform files (57 MB) are not committed; each script regenerates them. Cases 1, 1b, 2, 2b, 3, 4, 5a and 5c are complete.

## Sources checked

- Project-Margay issues #66, #70, #71, #73, #9 (`gh issue view N --comments`, read 2026-12-10).
- `okapi-hardware-audit/margay-power-path-lm66100.md`, `margay-power-path-decision.md` (sections 1-9), `margay-vmain-switchover.md`, `margay-rtc-cold.md` (read 2026-12-10).
- No LM66100, TPS7A05, TPS22917 or TPS797 datasheet was in `sourcing-brands/` or `okapi-hardware-audit/sources/` (searched by name). Downloaded from ti.com to the scratchpad `v4-checks/datasheets/`:
  - LM66100: https://www.ti.com/lit/ds/symlink/lm66100.pdf, SLVSEZ8A (March 2019, revised June 2019), 23 pages.
  - TPS7A05: https://www.ti.com/lit/ds/symlink/tps7a05.pdf, SBVS254D (February 2018, revised August 2019), 56 pages.
  - TPS22917: https://www.ti.com/lit/ds/symlink/tps22917.pdf, SLVSDW8B (September 2017, revised December 2021), 29 pages.
  - TPS797: https://www.ti.com/lit/ds/symlink/tps797.pdf, SLVS332J (March 2001, revised December 2016), 21 pages.
- ngspice: `conda create -y -n ngspice -c conda-forge --override-channels ngspice` succeeded; ngspice-41 (conda-forge build ha770c72_0).

## Log (findings appended as confirmed)

### Models (verified 2026-12-10 by running them)

- **LM66100: TI's unencrypted PSpice transient model**, SLVMD40 ("LM66100 Unencrypted PSpice Transient Model Package (Rev. B)"), model "Final 1.10", 23FEB2021, written against SLVSEZ8A. Runs in ngspice-41 in PSpice-compatible mode (`.spiceinit`: `set ngbehavior=psa`) once PSpice's library part `ZX` is supplied (`2-spice/zx_ngspice.lib`: an impedance equal to the control voltage times the 1-ohm reference both instances use). Port check against SLVSEZ8A §6.6 (CL 100 nF, RL 1 kΩ), CE edge to VOUT 90 % (measurement points are this study's choice): tON 88.8 / 40.7 / 27.3 µs at VIN 1.8 / 3.6 / 5 V, against 90 / 40 / 27 µs typical. RON at 200 mA: 91.7 mΩ at 3.6 V and 79.3 mΩ at 5 V, against 91 and 79 mΩ typical (§6.5). The model is typical-only, 25 °C, and by its own notes does not model leakage, quiescent current or temperature.
- **What TI's LM66100 model says about ST** (its header, "Final 1.10" note 2): ST changes "a fixed delay of 1us" after the CE comparator trips, independent of the FET's 27-40 µs turn-on. Measured in the port check: ST Hi-Z 0.90 µs after CE falls; ST low 0.91 µs after CE rises. So in this model U_B is told to turn off about 25 µs before U_A's FET is on, and U_A's body diode (modeled as a fixed 0.5 V, the typical VFWD) carries the load in between. Whether the silicon does the same is a bench question (below).
- **TI's LM66100 model does not model reverse current blocking in this configuration**: `V_V27 NOT_RVCUR 0 1` holds the RCB input permanently true, and its note 3 says RCB detection is "activated only when CE is connected to VOUT externally", which #66 does not do. Neither does the silicon, by SLVSEZ8A §8.3.2. In Figure 17's wiring each LM66100 conducts in either direction while it is on.
- **TPS7A05: TI's unencrypted PSpice transient model for the TPS7A0533P**, SBVM783, "Final 1.00", 15DEC2017. Two changes in a patched copy written by `2-spice/spice.py`: (1) TI's model has a 1 MΩ resistor from EN to GND (`R_R10`) that SBVS254D does not have (EN has only IEN, 10 nA typical, §6.5; §7.3.5 names no pull-down), raised to 1 TΩ so the model does not quietly supply #73's pull-down; (2) its generic subcircuits share names, with different contents, with the LM66100 file, so they are renamed. Port check: the model leaves regulation (VOUT = 95 % of 3.3 V, SBVS254D's dropout definition) at VIN = 3.393 V at 200 mA, a dropout of 258 mV, above the datasheet's 212 mV maximum (DBV, -40 to +85 °C), so it is pessimistic there. Its start-up from EN is 0.10 ms against tSTR 1.5 ms typical: its soft-start node starts charged at the operating point. Start-up time is therefore not taken from it, and it does not model temperature, so it cannot show the cold ramp-down behavior of §8.1.3: case 3 is checked against the rule, not reproduced.
- **TPS22917: TI's unencrypted model SLVMCE8 (Final 1.00, 14DEC2017) was tried and not used.** Under ngspice it gave turn-on times far from SLVSDW8B §7.6 (VIN 5 V, CL 1 µF, RL 10 Ω): 0.64 ms with CT open (datasheet 100 µs), 1.16 ms at CT 1 nF (4 ms), 5.8 ms at 10 nF (40 ms). Whether the fault is the port or the model was not resolved. A behavioral model from SLVSDW8B is used instead (`margay_v4.py`, `TPS22917_BEH`): after ON and VIN exceed 1 V (VIH minimum), a delay of (tON - tR) = 2.2 µs/pF x CT, then the output follows a ramp at SRON = 2300 (mV/µs)·pF / CT through RON = 80 mΩ (25 °C typical); fully on, it conducts both ways, since RCB acts only above IRCB = 0.5 A typical (SLVSDW8B §7.5, §9.4).
- **BAT43WS** (for #70): a diode fitted to the Diodes Inc. DS30100 Rev. 15-2 maxima, 0.33 V at 2 mA, 0.45 V at 15 mA, 1.0 V at 200 mA: IS 7.9 µA, N 2.31, RS 1.98 Ω.
- **Not modeled with a vendor model**: U6 (TPS797, core 3V3) is a current sink on VSYS (an LDO's input current is its output current plus 1.2 µA IQ, SLVS332J); U11 (MIC94090, Vs) is a current sink when on; the battery is an open-circuit voltage behind a resistance; USB is 5.0 V behind 0.5 Ω, with C6 at 2.7 µF effective, C5, R21 and the FT231X as 625 Ω (8 mA at 5 V, FT231X datasheet v1.6 §6 "nominal operational mode current of 8mA"; the resistor form is this study's choice).

### Case 3: U7's enable, #71's RC and #73's pull-down (verified: `2-spice/c3_enable.py`, `out/c3_enable.csv`)

Circuit: PC6 (an ideal 0/3.3 V source, 25 Ω when driving, released to Hi-Z at 40 ms as in a reset), R_EN 10 kΩ, C_EN to GND, optional R_PD to GND, U7 on TI's TPS7A0533P model (no EN pull-down of its own) at VSYS 4.5 V. C_EN 0.05 µF is this study's stand-in for a part at half its nominal value (a proposal, to bracket tolerance and aging; a 0.1 µF X7R at 3.3 V loses far less).

| R_PD | C_EN | EN high | PC6 low: EN to 0.4 V | EN 90 % to 10 % | PC6 high: EN to 0.9 V | PC6 released: EN to 0.4 V |
|---|---|---|---|---|---|---|
| none | 0.1 µF | 3.300 V | 2115 µs | 2203 µs | 319 µs | never (holds 3.3 V) |
| none | 0.05 µF | 3.300 V | 1058 µs | 1101 µs | 160 µs | never (holds 3.3 V) |
| 100 kΩ | 0.1 µF | 2.999 V | 1836 µs | 2002 µs | 325 µs | 20.2 ms |
| 100 kΩ | 0.05 µF | 2.999 V | 918 µs | 1001 µs | 163 µs | 10.1 ms |
| 1 MΩ | 0.1 µF | 3.267 V | 2085 µs | 2181 µs | 320 µs | 210 ms |
| 1 MΩ | 0.05 µF | 3.267 V | 1042 µs | 1090 µs | 160 µs | 105 ms |

Against SBVS254D: §8.1.3 asks at least 100 µs of EN ramp-down below 15 °C. The datasheet does not say between which levels; measured either from 3.3 V to VEN(LO) = 0.4 V or 90 % to 10 %, every row passes by 9 to 22 times, including the released (reset) fall. EN high is above VEN(HI) = 0.9 V minimum in every row. The rise to 0.9 V (160-325 µs) is inside the firmware's 6 ms settle named in #71. The numbers reproduce #71's and #73's hand calculations (2.1 ms, 0.32 ms, 3.0 V, 21 ms, 0.21 s). Without R_PD a released PC6 leaves EN at whatever C_EN holds; the model has no EN leakage (IEN 10 nA typical, no direction given), so "never" means "only by leakage", which is #73's point.

### Case 2b: #70's 100 µF at the clock's VBAT, at a cold start (verified: `2-spice/c5_rtc.py`, `out/c5_rtc.csv`)

Circuit: VSYS steps to 4.5 V in 50 µs; U6 behavioral from SLVS332J (3.3 V; output current limit ISC 190 mA typical, 300 mA maximum, given only at VO = 0 V and held constant here as a proposal; dropout as 10.5 Ω from 105 mV typical at 10 mA); C14 1 µF and C4 0.1 µF on 3V3; the core as 384 Ω (8.6 mA); D4 (BAT43WS fit) from 3V3 to the clock's VBAT; C_RTC and C19 0.1 µF there; the clock as 1 MΩ (3 µA, IBATT in 19-5312, a proposal); optionally the coin cell, 3.0 V through 1 kΩ and a second BAT43WS (#70). "PG" is the TPS797's trip at 90 % of VOUT, 2.97 V (SLVS332J §6.5).

| C_RTC effective | Coin cell | U6 current limit | VBAT node at start | 3V3 to 2.97 V | D4 peak current |
|---|---|---|---|---|---|
| none (C19 only) | no | 190 mA | 0 V | 0.046 ms | 8.6 mA |
| 50 µF | no | 190 mA | 0 V | 0.63 ms | 183 mA |
| 100 µF | no | 190 mA | 0 V | 1.23 ms | 185 mA |
| 100 µF | no | 50 mA | 0 V | 5.33 ms | 48 mA |
| 100 µF | yes | 190 mA | 2.7 V | 0.045 ms | 43 mA |
| 50 µF | yes | 190 mA | 2.7 V | 0.045 ms | 42 mA |

Against the BAT43WS ratings (DS30100 Rev. 15-2): IFM 200 mA continuous, IFRM 500 mA (t < 1 s), IFSM 4.0 A (t < 10 ms). The 185 mA peak lasts about a millisecond: inside IFRM and IFSM. **Pass.** What #70 costs at a cold start with an empty VBAT capacitor (no coin cell, or the first power-up): U6 runs in current limit until the capacitor reaches about 3 V less D4's drop, and 3V3 reaches PG 1.2 ms after VSYS instead of 0.05 ms; with a weak U6 (50 mA, a proposal: SLVS332J gives no minimum ISC) it is 5.3 ms. With the coin cell in place the capacitor already sits near the cell's voltage and the start is unchanged. The ATmega's own power-on reset against a slow 3V3 ramp was not checked here. The fitted BAT43WS is from maxima at 2-200 mA and is not valid at the clock's microamps, so this table gives no VBAT voltage in sleep.

### Case 5c: the pack pulled while the logger runs on it, no USB (verified: `2-spice/c6_risks.py c`, `out/c6c.csv`)

Circuit: the full path with TI's LM66100 and TPS7A05 models; pack 4.5 V behind 0.75 Ω, disconnected at 1 ms; the core 3V3 from a behavioral U6 (as in case 2b) on VSYS; PC6 follows the core 3V3 when 3V3_AUX is on (EN through #71's 10 kΩ and 0.1 µF, #73's 100 kΩ). Loads as in case 1; "aux off" is sleep with the core still at 8.6 mA (this study's simplification: the real sleep load is microamps, which only slows the fall).

| Load | VSYS effective C | 3V3_AUX | VSYS at removal | VSYS 90 % to 10 % | VSYS from removal to 1.3 V (U7 UVLO) | Largest VEN - VIN |
|---|---|---|---|---|---|---|
| 30 mA | 70 µF | on | 4.475 V | 27.1 ms | 9.85 ms | 0 mV |
| 30 mA | 200 µF | on | 4.453 V | 75.4 ms | 26.8 ms | below 0 |
| 210 mA | 70 µF | on | 4.439 V | 20.9 ms | 3.07 ms | 538 mV |
| 710 mA | 70 µF | on | 4.019 V | 0.64 ms | 0.36 ms | 1216 mV |
| 8.6 mA (core only) | 70 µF | off | 4.493 V | 43.1 ms | 28.3 ms | below 0 |

Against SBVS254D: §8.1.3 asks at least 10 ms of IN ramp-down below 15 °C (endpoints not given), and §7.3.5 says "VEN must not exceed VIN". **The light-load rows meet the 10 ms reading and the heavy-load rows do not; with 3V3_AUX on at 210 mA or more, EN (held by C_EN) also stays above a collapsing VSYS by 0.5-1.2 V.** What it means (interpretation): this happens only when a pack is pulled from a logger that is awake with a heavy 3V3_AUX or Vs load and no USB. The board is losing power anyway; the datasheet's consequence is at the next start below 15 °C (a partial start, or up to 130 ms of delay), and the cost of VEN > VIN is not stated. On v3.0 the IN rule was broken at every sleep (#69); on v4 only at a pack pull under load. I do not think it needs a part; it belongs in the bench list.

### A behavioral LM66100, and why (verified: `2-spice/lm66100_beh.lib`, `c0b_beh_check.py`)

TI's LM66100 model stopped converging (timestep too small, or hanging) at the USB plug-in handover in every configuration tried: two solver settings, a 100 ns filter on its comparator, a softer body-diode coefficient (n 0.0001 to 0.05), and a 1 nF stand-in on VUSB_SS. In the one plug-in run that did complete (3.8 V pack, 30 mA), its CE comparator flipped back to "off" each time its tON capacitor reached the switching threshold, inside a hysteresis band where both states are valid, so U_A's FET never closed; that flip happens at a discontinuity of the model and is not trusted as physics. A smooth behavioral model was written from SLVSEZ8A instead (values listed in the file's header: VON -150 mV and VOFF +35 mV typical, as parameters; RON 141/91/79 mΩ at 1.8/3.6/5 V; VFWD 0.5 V at 10 mA; ST 100 Ω with tST 1 µs; tON 90/40/27 µs as the gate's 50 % point; tOFF 2 µs; no RCB, per §8.3.2). Port check (SLVSEZ8A §6.6 bench): RON 91.0 and 79.0 mΩ; VFWD 0.499 V; ST Hi-Z 1.26 µs and low 0.98 µs after the CE edge; VOUT to 90 % in 78.5 µs at 1.8 V and 34.8 µs at 3.6 V (the channel starts conducting a little before the gate's 50 % point, and the body diode pre-charges the output), against 90 and 40 µs. Against TI's model on two unplug cases (4.2 V, 210 mA, 47 µF; 3.8 V, 30 mA, 47 µF): droop 138 against 152 mV and 21 against 24 mV, handover 31 against 34 µs and 34 against 38 µs. **The behavioral model is about 10 % optimistic beside TI's.** Cases 1, 1b, 2, 4 and 5 use it as the primary model, with TI's model as a cross-check column wherever TI's converges.

### Case 1b and 4: USB plugged in with the pack present (verified: `2-spice/c2_plugin.py`, `out/c2_plugin.csv`, `out/c2_thresholds.csv`)

Circuit: the full path; USB at 5.0 V behind 0.5 Ω; the TPS22917 ramp (C_CT 0.1 µF: 23 V/s) starts 0.3 V below the pack (the 220 ms delay and the ramp below the pack carry no load and are skipped); VSYS 47 µF effective (the study's worst case); pack behind 0.75 Ω.

**The plug-in handover is worse than the unplug handover, and the soft-start is why.** SLVSEZ8A's own Figure 19 (3.3 V to 5 V) hands over with USB 1.7 V above the other input, so U_A's body diode carries the load the moment U_B lets go. Behind the TPS22917, USB arrives as a 23 V/s ramp, and U_A enables when VUSB_SS is only |VON| (150 mV typical) above the loaded pack. U_B is off about 4 µs later (tST 1 µs plus tOFF 2 µs), but U_A's FET needs tON (27-40 µs), and its body diode cannot conduct until VSYS has fallen about 0.5 V below VUSB_SS. VSYS carries the whole load alone in between.

| Pack (open circuit) | Load | VUSB_SS at handover | VSYS before | VSYS minimum | Dip | Time VSYS < 3.512 V | Peak USB current |
|---|---|---|---|---|---|---|---|
| 3.8 V | 30 mA | 3.930 V | 3.775 V | 3.758 V | 17 mV | 0 | 514 mA |
| 3.8 V | 210 mA | 3.795 V | 3.624 V | 3.208 V | 416 mV | 5920 µs | 1906 mA |
| 3.8 V | 710 mA | 3.769 V | 3.665 V | 3.093 V | 571 mV | 11990 µs | 2119 mA |
| 4.2 V | 30 mA | 4.330 V | 4.175 V | 4.160 V | 15 mV | 0 | 535 mA |
| 4.2 V | 210 mA | 4.195 V | 4.025 V | 3.603 V | 421 mV | 0 | 1435 mA |
| 4.2 V | 710 mA | 4.177 V | 4.072 V | 3.495 V | 576 mV | 723 µs | 1466 mA |
| 4.5 V | 30 mA | 4.630 V | 4.475 V | 4.461 V | 13 mV | 0 | 550 mA |
| 4.5 V | 210 mA | 4.495 V | 4.325 V | 3.904 V | 422 mV | 0 | 935 mA |
| 4.5 V | 710 mA | 4.479 V | 4.377 V | 3.799 V | 578 mV | 0 | 1079 mA |

The peak USB current is the inrush when U_A's FET closes onto a VSYS that has drooped; the behavioral TPS22917 is an 80 mΩ switch behind its ramp and does not limit current, so these peaks are an upper bound that only the real TPS22917 (a source follower while it ramps) can settle. The TPS22917's rating was not checked against them. Reverse current into the pack: 0 in every row (U_B is off before U_A conducts).

**The handover cycles at 210 mA.** At 210 mA the plug-in does not hand over once: ST_A toggled 231 times over 7.2 ms (4.2 V pack, typical thresholds), because each time U_A's FET closes, the inrush pulls VUSB_SS down far enough that the pack sits above it by VOFF, U_A turns off, U_B takes the load back, and the cycle repeats until the ramp has risen far enough. At the datasheet's limits:

| Pack | Load | VON | VOFF | Pack IR rise (0.75 Ω x load) | ST_A edges | Cycling lasts | VSYS minimum | Time < 3.512 V |
|---|---|---|---|---|---|---|---|---|
| 4.2 V | 210 mA | -150 mV | +35 mV | 157.5 mV | 231 | 7.24 ms | 3.603 V | 0 |
| 4.2 V | 210 mA | -80 mV | 0 mV | 157.5 mV | 299 | 7.30 ms | 3.554 V | 0 |
| 4.2 V | 30 mA | -80 mV | 0 mV | 22.5 mV | 1 | 0 | 4.160 V | 0 |
| 4.2 V | 210 mA | -250 mV | +80 mV | 157.5 mV | 1 | 0 | 3.915 V | 0 |
| 3.8 V | 210 mA | -80 mV | 0 mV | 157.5 mV | 289 | 7.32 ms | 3.160 V | 7366 µs |

**The ST timing bracket.** TI's model, with ST's delay changed from 1 µs to 40 µs (a what-if: ST releasing only once U_A's FET is on), handed over cleanly at 3.8 V and 30 mA: no dip, U_A on 0.9 µs after ST, U_B off 2.6 µs after ST, no reverse current into the pack. The other what-if points did not converge. So the silicon's order of ST against the FET decides whether the plug-in handover is make-before-break; SLVSEZ8A gives tST only "VCE transitions from low to high" (turning off), 1 µs, and says nothing for turning on.

### Case 1: USB unplugged with the pack present (verified: `2-spice/c1_unplug.py`; rows pasted from `out/c1_unplug.txt`, 25 of 36 points done)

Circuit: the full path; behavioral LM66100 (primary) and TI's LM66100 (cross-check column); TI's TPS7A05 for U7; pack behind 0.75 Ω (ASSUMED in `margay-vmain-switchover.md`); USB opened at 1 ms. Loads from `margay-power-path-decision.md` §3 and §6: 30 mA (8.6 mA core + 21.4 mA 3V3_AUX), 210 mA (8.6 + 201.4), 710 mA (+ 500 mA Vs). The VSYS effective capacitance is swept, since it is a parameter this study chose: 47 µF (the study's worst case for two GRM31CR61A107MEA8L), 70 µF, 100 µF. "Gap" is from U_A's ST going low to the pack carrying half the load. Pass criterion: VSYS ≥ 3.512 V (TPS7A05 3.3 V + 212 mV maximum dropout at 200 mA, DBV, -40 to +85 °C, SBVS254D §6.5).

| Pack | Load | C eff | Gap | VSYS at U_A off | VSYS min | Droop | Droop, TI model | Time < 3.512 V | 3V3_AUX min |
|---|---|---|---|---|---|---|---|---|---|
| 3.8 V | 30 mA | 47 µF | 33.7 µs | 3.765 V | 3.744 V | 21 mV | 24 mV | 0 | 3.298 V |
| 3.8 V | 210 mA | 47 µF | 34.4 µs | 3.763 V | 3.612 V | 150 mV | 168 mV | 0 | 3.262 V |
| 3.8 V | 210 mA | 100 µF | 36.6 µs | 3.764 V | 3.624 V | 140 mV | 140 mV | 0 | 3.273 V |
| 3.8 V | 710 mA | 47 µF | 34.7 µs | 3.755 V | 2.793 V | 962 mV | 970 mV | 2929 µs | 2.592 V |
| 3.8 V | 710 mA | 100 µF | 41.9 µs | 3.758 V | 3.213 V | 545 mV | 546 mV | 2853 µs | 2.973 V |
| 4.0 V | 210 mA | 47 µF | 32.7 µs | 3.960 V | 3.817 V | 143 mV | 160 mV | 0 | 3.262 V |
| 4.0 V | 710 mA | 100 µF | 41.3 µs | 3.959 V | 3.407 V | 552 mV | 553 mV | 2791 µs | 3.155 V |
| 4.2 V | 30 mA | 47 µF | 30.5 µs | 4.165 V | 4.146 V | 19 mV | 22 mV | 0 | 3.299 V |
| 4.2 V | 210 mA | 47 µF | 31.1 µs | 4.163 V | 4.025 V | 139 mV | 152 mV | 0 | 3.263 V |
| 4.2 V | 710 mA | 47 µF | 31.4 µs | 4.156 V | 3.183 V | 973 mV | no convergence | 178 µs | 2.952 V |

Every 30 mA and 210 mA point passes, including a 3.8 V pack with 47 µF. **Every 710 mA point at 3.8-4.0 V fails, and mostly not because of the handover**: 500 mA of Vs through a 0.75 Ω pack drops VBAT+ to 3.28 V (3.8 V pack) and 3.47 V (4.0 V) in steady state, below the floor whatever the capacitance. The decision note's C = I x 44 µs / ΔV table leaves out the pack's resistance; the time-below-floor column is mostly that steady state. Reverse current into the pack: 0 at every point. Back into the USB node: at most 7.6 mA (VSYS's bulk feeding C6, R21 and the FT231X as VUSB decays, below the TPS22917's 0.5 A RCB threshold, so it is not blocked); harmless.

### Case 2: pack connected to a dead board, inrush through U_B (verified: `2-spice/c4_coldstart.py`; 9 of 24 points done)

Circuit: no USB; pack (4.8 V, a fresh alkaline pack's open-circuit top from `margay-power-path-lm66100.md`) behind R_pack and a lead inductance, both swept as proposals; C12; U_B; VSYS's bulk at 70 µF effective, and 200 µF (the two parts' nominal value, which is close to what they hold near 0 V, where the inrush happens). Current through U_B, peaks from 1 µs moving averages (TI's model throws sub-nanosecond spikes of hundreds of amperes that carry no charge; the window is this study's choice).

| R_pack | Lead L | VSYS C | Peak through U_B | Time above 2.5 A | TI model: peak | TI model: time above 2.5 A | VBAT+ max |
|---|---|---|---|---|---|---|---|
| 0.1 Ω | none | 70 µF | 24.8 A | 34 µs | 20.7 A | 32 µs | 4.80 V |
| 0.1 Ω | none | 200 µF | 25.7 A | 93 µs | 21.2 A | 92 µs | 4.80 V |
| 0.1 Ω | 1 µH | 70 µF | 16.4 A | 28 µs | 15.5 A | 33 µs | 5.09 V |
| 0.25 Ω | none | 200 µF | 13.3 A | 127 µs | 11.9 A | 124 µs | 4.80 V |
| 0.25 Ω | 1 µH | 200 µF | 11.9 A | 128 µs | 11.2 A | 125 µs | 4.80 V |
| 0.75 Ω | none | 70 µF | 5.0 A | 41 µs | 4.9 A | 50 µs | 4.79 V |

Against SLVSEZ8A §6.1 (absolute maximum): ID,PLS (body diode) 2.5 A for at most 0.1 ms at 0.2 % duty; ISW,PLS (switch) 2.5 A for at most 120 ms at 2 % duty. **Every point exceeds 2.5 A, by 2 to 10 times, for 28-128 µs.** U_B turns on about 40 µs after its VIN passes 1.5 V, so the first part of each pulse is in the body diode, whose limit is the tighter one. Both models agree within about 20 %. Not shown here: the 5.4 V (lithium) rows, still running. This is new with v4: on v3.0, VBAT+ carried only C12 (1 µF). What it means (interpretation): an alkaline pack's own resistance and the leads will soften this on a real board, but nothing in the circuit limits it, and a fresh lithium or D-cell pack has less resistance than an AA alkaline one. Options to weigh (proposals, not checked): less VSYS capacitance, a slew-limited switch on the battery side like the TPS22917 on USB, or a series resistance on the battery input.

### Case 5a: a fresh pack against a weak USB port (verified: `2-spice/c6_risks.py a`, `out/c6a.csv`)

Behavioral LM66100, typical thresholds; USB behind 0.5 Ω, pack behind 0.75 Ω (both ASSUMED in the earlier studies); 47 µF; last 25 ms of each run.

| Pack | USB source | Load | ST_A transitions in the run | Source at the end | VSYS range, last 25 ms |
|---|---|---|---|---|---|
| 4.95 V | 4.90 V | 210 mA | 0 | pack | 4.776 V |
| 4.95 V | 4.90 V | 30 mA | 0 | pack | 4.925 V |
| 4.95 V | 4.75 V | 210 mA | 0 | pack | 4.776 V |
| 4.80 V | 4.90 V | 210 mA | 1342 | both, alternating | 4.224-4.244 V |
| 5.40 V | 5.00 V | 210 mA | 0 | pack | 5.227 V |
| 4.95 V | 5.00 V | 210 mA | 1307 | both, alternating | 4.344-4.365 V |
| 4.80 V | 4.90 V | 30 mA | 0 | pack | 4.775 V |

**At 210 mA, a pack and a USB port within about 0.1-0.2 V of each other make the pair oscillate continuously**, sharing the load. VSYS stays well above the floor (20 mV of ripple), so nothing browns out. The mechanism: moving 210 mA from one source to the other raises the unloaded one and drops the loaded one by about (0.5 + 0.75) Ω x 210 mA = 0.26 V, more than the CE comparator's hysteresis (VON - VOFF: 185 mV typical, 80 mV at the datasheet's limits). `margay-power-path-lm66100.md` expected that hysteresis to prevent chattering; at 30 mA it does, at 210 mA it does not. Fresh alkaline packs (4.68-4.95 V) against USB ports (4.75-5.25 V) put Margay in this band often.

## Bench questions only a real board can answer

1. Pack insertion: the inrush through U_B into VSYS with real packs (AA alkaline, D alkaline, lithium) and real leads, on a current probe; whether the LM66100 survives repeated insertions.
2. Plug-in handover: does the LM66100's ST release before its FET is on (TI's model and this study's behavioral model) or after it (the 40 µs what-if)? Scope ST_A, VSYS and VUSB_SS at a USB plug-in with the pack fitted, at 30 mA and at 200 mA of 3V3_AUX.
3. The TPS22917 as a source while it ramps: how far VUSB_SS sags when U_A closes onto a drooped VSYS, and its current then.
4. The chatter band: a pack and a bench supply as USB within 0.1-0.3 V of each other at 200 mA, ST_A on a scope.
5. The TPS7A05 below 15 °C: next start after a pack pull under load (partial start or delay), and whether VEN > VIN at that pull matters.
6. Effective capacitance of the two GRM31CR61A107MEA8L at 4-5 V and at -40 °C on the board (47 µF is the study's estimate).
7. Pack resistance in the cold: every margin above scales with it.

## Sources checked (continued)

- TI model zips fetched from ti.com/lit/zip: SLVMD40 (LM66100, sha256 43801010…), SBVM783 (TPS7A0533P, sha256 52aa5e6c…), SLVMCE8 (TPS22917, sha256 8b5a21de…); stored in the scratchpad `v4-checks/models/`, not in the repository (`2-spice/fetch_models.sh` refetches the first two; SLVMCE8 is not used).
- Datasheets read for limits: SLVSEZ8A, SBVS254D, SLVSDW8B, SLVS332J (above), BAT43WS DS30100 Rev. 15-2 (`v4-checks/datasheets/3a-bat43ws.txt`, downloaded by another agent), FT231X v1.6 (`sourcing-brands/FT231X-datasheet-v1.6.pdf`).
- Netlist: `kicad-cli sch export netlist` of `Project-Margay/Hardware/KiCAD/Margay.kicad_sch` at 74eb104 (scratch copy): U7 is TPS7A05 in DBV, U6 TPS797 with PG on PC2, C12 1 µF on VBAT+, C15 4.7 µF and C16 0.1 µF on 3V3_AUX.
- Dead ends: the TPS22917 model under ngspice (timing off by 4-7 times); TI's LM66100 model at the plug-in handover (no convergence, above).

## Summary for the coordinator

Ranked by consequence: (1) pack insertion drives 5-26 A through U_B for 28-128 µs against a 2.5 A pulsed limit; (2) the USB plug-in handover, behind the soft-start, leaves VSYS alone for U_A's full tON and dips 0.42 V at 210 mA (below the floor with a 3.8 V pack), and at 210 mA it cycles for about 7 ms; (3) at 200 mA, a pack and USB within about 0.2 V oscillate continuously (VSYS stays in regulation); (4) 710 mA with Vs fails at 3.8-4.0 V because of the pack's resistance, not the handover; (5) a pack pulled under load breaks the TPS7A05's IN ramp and VEN ≤ VIN rules. Passes: the unplug handover at 30 and 210 mA at every pack voltage and capacitance tried, with no reverse current into the pack; #71's EN RC with #73's pull-down (9-22 times the 100 µs rule); #70's 100 µF through D4 (inside the BAT43WS's ratings, at a cost of 1.2 ms on a cold 3V3 start).

### Case 5a, extra points (verified: `out/c6a_extra.csv`, finished after the hand-back)

| Pack | USB source | Load | ST_A transitions in the run | Source at the end | VSYS range, last 25 ms |
|---|---|---|---|---|---|
| 4.80 V | 4.90 V | 30 mA | 0 | pack | 4.775 V |
| 4.70 V | 5.00 V | 210 mA | 1287 | USB, still alternating | 4.334-4.362 V |
| 4.50 V | 5.00 V | 210 mA | 261 | USB, settled | 4.858 V |
| 4.95 V | 5.00 V | 30 mA | 0 | pack | 4.925 V |

**Correction to the summary above:** the oscillation band at 210 mA is wider than "0.1-0.2 V". A 4.70 V pack against 5.00 V USB (0.3 V apart) still oscillated through the last 25 ms. A 4.50 V pack (0.5 V apart) toggled 261 times during the handover, then settled on USB. At 30 mA, no point oscillated.

### Case 1, the full grid (verified: `out/c1_unplug.csv`, all 36 points, finished after the hand-back)

| Pack | Load | C eff | U7 model | Gap | VSYS min | Droop | Droop, TI model | Time < 3.512 V | 3V3_AUX min |
|---|---|---|---|---|---|---|---|---|---|
| 3.8 V | 30 mA | 47 µF | ti | 33.7 µs | 3.744 V | 21 mV | 24 mV | 0 µs | 3.298 V |
| 3.8 V | 30 mA | 70 µF | ti | 33.8 µs | 3.751 V | 14 mV | 16 mV | 0 µs | 3.299 V |
| 3.8 V | 30 mA | 100 µF | ti | 33.8 µs | 3.755 V | 10 mV | 11 mV | 0 µs | 3.300 V |
| 3.8 V | 210 mA | 47 µF | ti | 34.4 µs | 3.612 V | 150 mV | 168 mV | 0 µs | 3.262 V |
| 3.8 V | 210 mA | 70 µF | ti | 35.0 µs | 3.624 V | 139 mV | 139 mV | 0 µs | 3.269 V |
| 3.8 V | 210 mA | 100 µF | ti | 36.6 µs | 3.624 V | 140 mV | 140 mV | 0 µs | 3.273 V |
| 3.8 V | 710 mA | 47 µF | ti | 34.7 µs | 2.793 V | 962 mV | 970 mV | 2929 µs | 2.592 V |
| 3.8 V | 710 mA | 70 µF | ti | 36.2 µs | 2.817 V | 942 mV | 961 mV | 2897 µs | 2.612 V |
| 3.8 V | 710 mA | 100 µF | ti | 41.9 µs | 3.213 V | 545 mV | 546 mV | 2853 µs | 2.973 V |
| 4.0 V | 30 mA | 47 µF | ti | 32.1 µs | 3.945 V | 20 mV | 23 mV | 0 µs | 3.298 V |
| 4.0 V | 30 mA | 70 µF | ti | 32.2 µs | 3.951 V | 14 mV | 16 mV | 0 µs | 3.300 V |
| 4.0 V | 30 mA | 100 µF | ti | 32.2 µs | 3.956 V | 9 mV | 11 mV | 0 µs | 3.300 V |
| 4.0 V | 210 mA | 47 µF | ti | 32.7 µs | 3.817 V | 143 mV | 160 mV | 0 µs | 3.262 V |
| 4.0 V | 210 mA | 70 µF | ti | 33.4 µs | 3.824 V | 139 mV | 139 mV | 0 µs | 3.269 V |
| 4.0 V | 210 mA | 100 µF | ti | 35.0 µs | 3.824 V | 138 mV | 138 mV | 0 µs | 3.273 V |
| 4.0 V | 710 mA | 47 µF | ti | 33.0 µs | 2.991 V | 964 mV | 973 mV | 2930 µs | 2.774 V |
| 4.0 V | 710 mA | 70 µF | ti | 34.5 µs | 3.013 V | 942 mV | 957 mV | 2895 µs | 2.793 V |
| 4.0 V | 710 mA | 100 µF | ti | 41.3 µs | 3.407 V | 552 mV | 553 mV | 2791 µs | 3.155 V |
| 4.2 V | 30 mA | 47 µF | ti | 30.5 µs | 4.146 V | 19 mV | 22 mV | 0 µs | 3.299 V |
| 4.2 V | 30 mA | 70 µF | ti | 30.5 µs | 4.152 V | 13 mV | 15 mV | 0 µs | 3.300 V |
| 4.2 V | 30 mA | 100 µF | ti | 30.6 µs | 4.156 V | 9 mV | 10 mV | 0 µs | 3.301 V |
| 4.2 V | 210 mA | 47 µF | ti | 31.1 µs | 4.025 V | 138 mV | 152 mV | 0 µs | 3.263 V |
| 4.2 V | 210 mA | 70 µF | ti | 31.9 µs | 4.025 V | 140 mV | 140 mV | 0 µs | 3.270 V |
| 4.2 V | 210 mA | 100 µF | ti | 33.6 µs | 4.025 V | 139 mV | 139 mV | 0 µs | 3.274 V |
| 4.2 V | 710 mA | 47 µF | ti | 31.4 µs | 3.183 V | 973 mV | no convergence | 178 µs | 2.952 V |
| 4.2 V | 710 mA | 70 µF | ti | 33.3 µs | 3.206 V | 954 mV | no convergence | 223 µs | 2.972 V |
| 4.2 V | 710 mA | 100 µF | ti | 41.9 µs | 3.603 V | 557 mV | 558 mV | 0 µs | 3.249 V |
| 4.5 V | 30 mA | 47 µF | ti | 28.0 µs | 4.447 V | 18 mV | 20 mV | 0 µs | 3.300 V |
| 4.5 V | 30 mA | 70 µF | ti | 28.1 µs | 4.453 V | 12 mV | 14 mV | 0 µs | 3.301 V |
| 4.5 V | 30 mA | 100 µF | ti | 28.1 µs | 4.457 V | 8 mV | 10 mV | 0 µs | 3.302 V |
| 4.5 V | 210 mA | 47 µF | ti | 28.7 µs | 4.325 V | 136 mV | 140 mV | 0 µs | 3.264 V |
| 4.5 V | 210 mA | 70 µF | ti | 29.5 µs | 4.325 V | 138 mV | 138 mV | 0 µs | 3.271 V |
| 4.5 V | 210 mA | 100 µF | ti | 31.7 µs | 4.325 V | 139 mV | 139 mV | 0 µs | 3.275 V |
| 4.5 V | 710 mA | 47 µF | ti | 29.1 µs | 3.471 V | 981 mV | no convergence | 59 µs | 3.208 V |
| 4.5 V | 710 mA | 70 µF | ti | 31.2 µs | 3.496 V | 957 mV | 964 mV | 32 µs | 3.233 V |
| 4.5 V | 710 mA | 100 µF | ti | 43.2 µs | 3.905 V | 554 mV | 554 mV | 0 µs | 3.248 V |

Points below the 3.512 V floor: 10 of 36, all at 710 mA: 3.8 V/47u, 3.8 V/70u, 3.8 V/100u, 4.0 V/47u, 4.0 V/70u, 4.0 V/100u, 4.2 V/47u, 4.2 V/70u, 4.5 V/47u, 4.5 V/70u. Every 30 mA and 210 mA point passes.

### Case 2, first lithium points, and case 5b (pasted from `out/c4_coldstart.txt` and `out/c6b.txt` after the hand-back)

| Pack | R_pack | Lead L | VSYS C | Peak through U_B | Time above 2.5 A | VBAT+ max |
|---|---|---|---|---|---|---|
| 5.4 V | 0.1 Ω | none | 70 µF | 28.4 A | 40 µs | 5.399 V |
| 5.4 V | 0.1 Ω | none | 200 µF | 29.4 A | 94 µs | 5.399 V |
| 5.4 V | 0.1 Ω | 1 µH | 70 µF | 18.7 A | 29 µs | 5.734 V |

The lithium pack with 1 µH of lead rings VBAT+ to 5.73 V. That is above the LM66100's 5.5 V recommended maximum (SLVSEZ8A §6.3) and 0.27 V below its 6 V absolute maximum (§6.1). The rest of the case 2 sweep is still running.

**Case 5b (USB attach with no battery) did not run.** It failed to converge on its first point (C_CT 0.1 µF, 200 µF), with the TI TPS7A05 model and with the behavioral U7. The inrush charge for this case has not been simulated. The hand calculation in `margay-power-path-decision.md` §8 (5.5 mA into 240 µF) stands unchecked.

### Case 2, the full grid (verified: `out/c4_coldstart.csv`, all 24 points)

| Pack | R_pack | Lead L | VSYS C | Peak through U_B | Time above 2.5 A | TI model: peak | VBAT+ max |
|---|---|---|---|---|---|---|---|
| 4.8 V | 0.1 Ω | none | 70 µF | 24.8 A | 34 µs | 20.7 A | 4.799 V |
| 4.8 V | 0.1 Ω | none | 200 µF | 25.7 A | 93 µs | 21.2 A | 4.799 V |
| 4.8 V | 0.1 Ω | 1 µH | 70 µF | 16.4 A | 28 µs | 15.5 A | 5.091 V |
| 4.8 V | 0.1 Ω | 1 µH | 200 µF | 20.0 A | 91 µs | 18.0 A | 4.799 V |
| 4.8 V | 0.25 Ω | none | 70 µF | 12.9 A | 45 µs | 11.7 A | 4.798 V |
| 4.8 V | 0.25 Ω | none | 200 µF | 13.3 A | 127 µs | 11.9 A | 4.798 V |
| 4.8 V | 0.25 Ω | 1 µH | 70 µF | 10.6 A | 37 µs | 10.2 A | 4.798 V |
| 4.8 V | 0.25 Ω | 1 µH | 200 µF | 11.9 A | 127 µs | 11.1 A | 4.798 V |
| 4.8 V | 0.75 Ω | none | 70 µF | 5.0 A | 41 µs | 4.9 A | 4.794 V |
| 4.8 V | 0.75 Ω | none | 200 µF | 5.1 A | 151 µs | nan A | 4.792 V |
| 4.8 V | 0.75 Ω | 1 µH | 70 µF | 4.8 A | 42 µs | 4.7 A | 4.794 V |
| 4.8 V | 0.75 Ω | 1 µH | 200 µF | 5.0 A | 151 µs | nan A | 4.792 V |
| 5.4 V | 0.1 Ω | none | 70 µF | 28.4 A | 40 µs | 24.1 A | 5.399 V |
| 5.4 V | 0.1 Ω | none | 200 µF | 29.4 A | 94 µs | 24.6 A | 5.399 V |
| 5.4 V | 0.1 Ω | 1 µH | 70 µF | 18.7 A | 29 µs | 17.8 A | 5.734 V |
| 5.4 V | 0.1 Ω | 1 µH | 200 µF | 22.9 A | 91 µs | 20.8 A | 5.399 V |
| 5.4 V | 0.25 Ω | none | 70 µF | 14.8 A | 52 µs | 13.4 A | 5.398 V |
| 5.4 V | 0.25 Ω | none | 200 µF | 15.2 A | 132 µs | 13.6 A | 5.398 V |
| 5.4 V | 0.25 Ω | 1 µH | 70 µF | 12.1 A | 53 µs | 11.7 A | 5.398 V |
| 5.4 V | 0.25 Ω | 1 µH | 200 µF | 13.6 A | 132 µs | 12.7 A | 5.398 V |
| 5.4 V | 0.75 Ω | none | 70 µF | 5.7 A | 49 µs | 5.5 A | 5.394 V |
| 5.4 V | 0.75 Ω | none | 200 µF | 5.8 A | 171 µs | nan A | 5.392 V |
| 5.4 V | 0.75 Ω | 1 µH | 70 µF | 5.4 A | 49 µs | 5.4 A | 5.394 V |
| 5.4 V | 0.75 Ω | 1 µH | 200 µF | 5.7 A | 171 µs | nan A | 5.392 V |

All 24 points exceed the LM66100's 2.5 A pulsed limits. The lowest peak is 4.8 A; the highest VBAT+ is 5.734 V.
