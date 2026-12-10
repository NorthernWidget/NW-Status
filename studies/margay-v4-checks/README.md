# Margay v4: what can be checked without a board (2026-12-10)

Status: COMPLETE. Not simulated: USB attach with no battery fitted (the model would not settle), so the decision note's 5.5 mA into 240 uF at plug-in is still a hand calculation.

Andy: boards are costly in time and money, so check as much as possible before a v4.0.0-beta board. Seven agents did five checks against the KiCad design at Project-Margay 74eb104; the coordinator verified the load-bearing claims of each report against the netlist, the board or the datasheet (named in each report's commit message). The frame they worked from is `BRIEF.md`.

| Check | Report | Result in one line |
|---|---|---|
| 1a. Footprints on the current board | `1a-footprints-current-board.md` | No pin swapped on any IC, connector or discrete; C15 is the one land that would build wrong |
| 1b. Footprints and symbols for the v4 parts | `1b-footprints-v4-parts.md` | Every new IC has an exact footprint; four have no symbol; no new footprint has a courtyard |
| 2. SPICE of the v4 power path | `2-spice-power-path.md`, `2-spice/` | Unplug, enable RC and clock backup pass; battery insertion and USB plug-in do not |
| 3a. Datasheet review, power and clock | `3a-datasheet-review-power-clock.md` | Ten of twelve changes meet their datasheets; the clock's VCC fall time fails today and nothing fixes it |
| 3b. Datasheet review, protection and signal | `3b-datasheet-review-protection-signal.md` | The TPD4E1U06 plan holds; the battery clamp and VREF need decisions |
| 4. Rework plan for the 2023 boards | `4-rework-plan.md`, `4-rework/` | #84, #61, #67, #68, #69 and parts of #66 and #70 testable by hand |
| 5. Production script | `Project-Margay/Production/make_production.sh` (25f97c8), `5-production-script.md` | Builds and matches the 2023 package; gated today by C10's two courtyard overlaps |

## Faults, worst first

A fault here would make a bad v4 board, or a board that fails in the field, if nothing changes.

1. **Battery insertion drives 4.76-29.44 A through U_B (LM66100), above 2.5 A for 28-171 us, at all 24 points of the grid** (pack 4.8 and 5.4 V, 0.1-0.75 ohm, 0 or 1 uH, 70 or 200 uF on VSYS; `2-spice/out/c4_coldstart.csv`, `2-spice/plots/`), against 2.5 A pulsed for the body diode (SLVSEZ8A §6.1, verified). New with v4: the 2 x 100 uF on VSYS charges through U_B, where v3.0's VBAT+ carried 1 uF. A fresh 5.4 V lithium pack with 1 uH of lead (about a meter of wire; the inductance is the agent's proposal) also rings VBAT+ to 5.737 V, above the 5.5 V recommended input and 0.26 V under the 6 V absolute maximum (SLVSEZ8A §6.1, §6.3, verified), at 18.7 A peak (coordinator's rerun of `c4_coldstart_5.4_r0.1_l1u_70u_u7ti_lmbeh`). (2)
2. **USB plug-in sags VSYS** to 3.208 V for 5.9 ms at 210 mA with a 3.8 V pack, U_A chattering about 7 ms, because the TPS22917 soft-start ramps USB slowly past the pack. At 210 mA a pack and USB up to 0.3 V apart oscillate (4.70 V pack against 5.00 V USB: 1287 toggles, still switching at the end of the run), with VSYS held at 4.33-4.36 V; at 30 mA nothing oscillates. Fresh alkalines against an ordinary USB port land in this band. From a behavioral LM66100; TI's model would not converge at this point. (2)
3. **The DS3231M's VCC falls too fast at every sleep:** U7 (TPS7A0533P, verified) discharges 4.8 uF through 120 ohm, 2.70 to 2.45 V in 56 us (recomputed) against 300 us minimum (19-5312 Rev 5 p3). No issue fixes it. (3a)
4. **D4 can charge the CR1220** in today's KiCad schematic: anode on 3V3, cathode on BT1+ with nothing in series (verified; D4 added b82f7d8). #70's series diode and 1 kOhm must land with it. (3a)
5. **#66 depends on #50**: without it, with no battery, the FT231X's 3V3OUT drives the core through Q2 during the soft-start. (3a)
6. **The TVS0500 on VBAT+ clamps at 8.6-9.5 V** against 6 V on U6 and U8; no lower-clamping nA-leakage part exists. (3b)
7. **VREF reaches PA3 directly** (verified: U13, J3.6, U1.34), so the clamp alone lets about 30 V for tens of ns onto a 3.8 V pin; a 1 kOhm at U1.34 is proposed. (3b)
8. **#40 as written leaves the deselected I2C segment without pull-ups.** (3b)
9. **#53's "100 uF" on 3V3_AUX would break the TPS7A05's 22 uF output limit**; the room study's 0.1 + 4.7 uF stays inside. (3b)
10. **Library gaps before layout:** no symbol for the LM66100, TPD4E1U06, TVS0500 or TS5A23157 (verified); the TVS0500's center pad must be a GND pin; no courtyard on any new footprint (verified) and on most existing ones; the 100 uF 1206 has no ceramic land (Okapi's C43 is on `C1206_TANT`, verified). (1a, 1b)
11. **The board lags the schematic in three places, all Andy's v3.1 layout:** C15 on an 0805 land for an 0603 part (verified), C5 on VUSB (#67), WD_WAKE unrouted (#61). (1a)
12. **J2 and J3 name Phoenix MPNs with On Shore's maker and Digi-Key numbers** (verified), and the 1.1 mm hole fits Phoenix only. (5, 1a, 3b)
13. **The Vs output at 500 mA (710 mA total) fails from a 3.8-4.0 V pack** through 0.75 ohm of pack resistance, handover or not: VSYS ends at 3.213 and 3.407 V against the 3.512 V floor. At USB unplug, 100 uF effective on VSYS carries it from 4.2 V and up (minimum 3.603 V at 4.2 V, 3.905 V at 4.5 V); 47 and 70 uF do not. Every 30 mA and 210 mA unplug point passes (36-point grid, `2-spice/out/c1_unplug.csv`). (2)
14. **Pulling the pack while awake under load** breaks the TPS7A05's 10 ms ramp-down rule below 15 C and puts EN above VIN; asleep it passes. A bench item. (2)
15. **#59 makes the crystal's load mismatch worse:** the ECS-80-12 asks 12 pF and C2/C3 are 12 pF (verified), giving 6 pF plus stray. 15-18 pF proposed. (3b)
16. **#61's interval bound leaves out the TPL5010's drift:** 571-638 s at 57.6 kOhm, so firmware's longest blocking task should be about 571 s; PA7's pull-up must stay off against the push-pull WAKE. (3a, 4)
17. **The 2.7 V brown-out (efuse 0xFD) is only in the repository**; the published board package 0.3.1 still burns 0xFE (1.8 V), below the 2.4 V the ATmega needs at 8 MHz. (coordinator, 2026-12-10)
18. Lower rank, survived by the 2023 boards: passive lands wider than the makers', several IC pads short of the makers', ISP1 without a pin-1 mark. (1a)

## What passes

- Every pin of every IC, connector and discrete on the board. (1a)
- Exact footprints for the LM66100, TPS22917, TPD4E1U06 (and ST's USBLC6-4), TVS0500, TS5A23157 and MPD BK-916. (1b)
- USB unplug with a pack fitted: 30-37 us gap, 9-150 mV droop, no back-current. (2)
- #71's enable RC with #73's pull-down: EN falls in 1.8-2.1 ms against 100 us. (2, 3a)
- #70's 100 uF at the clock's VBAT: D4 peaks at 185 mA within its ratings. (2)
- The TPD4E1U06 on every signal line: leakage, capacitance, working voltage and cold limit. (3b)
- The production pipeline against the 2023 package: nine Gerber layers one for one, drill and placement differences all traced to commits. (5)

## Questions for Andy, by area

**Power path (#66).** (1) Limit pack-insertion inrush (less VSYS capacitance, a slew-limited switch, or series resistance), or accept it? (2) Fix the plug-in sag and the oscillation in the design (more CE hysteresis, a faster USB ramp, other ST wiring), or measure on the bench first? (3) Must Vs deliver 500 mA from a 3.8-4.0 V pack? (4) #50: #66's form (Q2 kept, 3V3OUT on its own capacitor) or Option A (Q2, Q3 and R19 removed)? (5) Add 1 uF on VUSB_SS at U_A's input, as TI's §10 asks? (6) Accept VBAT+ floating up with no pack fitted?

**Clock (#70, #71, #73, #48).** (7) The fall-time fault: run the DS3231M from VBAT only (VCC grounded), use the non-P TPS7A0533, or accept it? (8) Which CR1220 maker, which sets the reverse-charge limit #70's diode must meet? (9) #70's 1 kOhm part. (10) #73's pull-down, 100 kOhm or 1 MOhm, and part. (11) #48: 10 kOhm or larger, and the board's ERJ-2RKF1002X rather than the issue's Yageo?

**Protection and signal.** (12) Accept the TVS0500 clamping above 6 V? (13) VREF's 1 kOhm at U1.34? (14) USBLC6-4 as second source with pin 5 open, or ask ST? (15) C7/C8 on the FT231X side of R3/R4, as FTDI draws it, or dropped? (16) #40: switch SCL in v4, and which segment keeps R16? (17) C2/C3 at 12 pF or 15-18 pF? (18) Cut the ground plane under U12 (#57)?

**Parts and library.** (19) J2/J3: Phoenix (1.1 mm) or On Shore (1.3 mm), or one land for both? (20) The 4.7 uF 0603: GRT188R61C475KE13J or GRM188Z71C475KE21D? (21) The 100 uF 1206 land, and should Okapi's C43 leave `C1206_TANT`? (22) Courtyards as build rules in NW-Cold-Silicon (0.25 mm proposed) and the DRC check back on? (23) A pin-1 mark on AVRISP? (24) Keep the wider passive lands? (25) Plate H1 as an earth lug? (26) Surface finish: ENIG, which MPD asks for under BT1's negative contact?

**Production.** (27) DNP flags on H1, H2, JP1-JP3 and U$1? (28) Title-block revision and date for the beta, and the tag format? (29) Board thickness 1.6 mm? (30) Where the shared position script lives? (31) Keep the DRC report printout when the gate refuses? (32) Publish the board package as 0.3.2 with the 2.7 V brown-out?

**Bench (2023 boards).** (33) How many boards, which serials, which carry the U13 blob of #44? (34) The equipment: scope, logic analyzer, hot air, the meter for 1.6 uA. (35) A freezer reading of VREF in #84's confirmation? (36) #61 by route A (PA7 at the chip) or B (J2 pin 6)? R10 at 57.6 kOhm on the test board? (37) Who writes the test firmware (heartbeat, OSF logging, sleep variants)? (38) #69's design: 6 boards, 1 min, 48 h, the failure definition.
