# Check 4: bench plan for testing v3.1 and v4 changes on 2023 Margay v3.0 boards by rework

Status: COMPLETE

2026-12-10. Every change below is tried on a board from the 2023 Caltronics run (Eagle `Project-Margay/Hardware/Margay.brd`, last design commit f2cbf69), with no new fabrication. Coordinates are Eagle board millimeters, origin at the lower-left corner of the outline (the board spans 0-50.145 mm in x and 0-30.404 mm in y; the USB-C connector is at the top edge, J2's ten terminals on the left, J3's six on the right). Each was read from the `.brd` with `4-rework/brd.py` and `4-rework/nets.py` this session. The crops in `4-rework/*.png` are the production Gerbers (`Production/Margay_3v0_2023-08-01.zip`) rendered with gerbv and marked by `4-rework/crop.py` (commands at the end).

Pictures: gold is exposed copper (solder-mask opening), copper-brown is a covered trace, white is silkscreen, black is a drilled hole. **Every via on the 2023 boards is open on both sides** (verified: the via at (11.303, 18.415) has a flash in `soldermask_top.gbr` and `soldermask_bottom.gbr`), so a via is a usable test point and solder point.

What this plan gives Andy, in short: (1) the #84 rework and a bench check for rc.2, with a cold reading added; (2) a WAKE bodge for #61 with two routes, the firmware change it needs, and a test that fails without the fix; (3) a freezer experiment for #69 that changes one thing at a time; and (4) a table of every open v4.0.0 issue saying which can be tried on a 2023 board and what that would prove.

## How to read the measurements

- **DMM** is a handheld multimeter. A board on **battery** has a pack on J3 (VBAT+ pin 4, VBAT− pin 3). **On USB** means a cable to J4.
- Good ground points: ISP1 pin 6 (through-hole, (36.957, 1.524)), J3 pin 1 (screw terminal), J2 pins 1 and 7. 3V3 (core) is at ISP1 pin 2 (36.957, 6.604). RST is at ISP1 pin 5 (34.417, 1.524).
- 3V3_AUX is the switched rail (clock VCC, SD card, sensors). **The firmware switches it off before every sleep** (`turnOffSDcard()` calls `powerAux(OFF)`, Margay_Library `src/Margay.cpp` line 601, verified), so anything on 3V3_AUX reads 0 V while the logger sleeps. Measure such points while the board is awake, for example in a sketch that holds `powerAux(ON)`.

---

## 1. #84: rework U13 and R19, then confirm v3.0.0-rc.2

### What the files say

- U13 sits at (45.466, 20.066), rotated 180°, SOT-23-6. Pin 1 (46.416, 21.366) is FILTER on net N$11 to C17 (0.1 µF at (49.149, 19.812)). Pin 2 (45.466, 21.366) GND. Pins 3 and 4 3V3_AUX (IN and EN). Pins 5 and 6 VREF (44.516-46.416, 18.766), which also reaches J3 pin 6, C18 and U1 PA3. Verified (brd).
- R19 sits at (42.342, 19.812), 0402, vertical. Pad 1 (42.342, 20.462) is 3V3, the pad toward the USB connector. Pad 2 (42.342, 19.162) is N$6, Q2's gate, which Q3 grounds while USB is present. Verified (brd); this matches `docs/v3.0-as-built-checks.md`.
- Both BoMs give U13 the Digi-Key number MAX6070BAUT18+TCT-ND; the run carried MAX6071 (#44, confirmed by Bobby Schulz). R19 on the run is 100 Ω (`311-100LRCT-ND`, 2023-03-17 BoM); the corrected BoM (2026-11-04) has 100 kΩ RC0402FR-07100KL (311-100KLRCT-ND). Verified (both CSVs).
- **About 26 boards were field-repaired with a solder blob from U13 pin 1 to pin 2** (#44, closed: "Approximately 26+ boards were repaired this way"). Verified (issue text).
- MAX6070/MAX6071 datasheet (Maxim 19-6355 Rev 8, 8/18, Farnell copy, read this session): pin 1 is FILTER on the MAX6070 ("Connect a 0.1µF capacitor from FILTER to ground... Leave unconnected, if not used") and GNDF (ground force) on the MAX6071. Top marks: MAX6070AAUT18+T **ACPH**, MAX6070BAUT18+T **ACPI**, MAX6071AAUT18+T **ACPZ** (Ordering table). Output accuracy at 25 °C, AUT18 table: A grade ±0.04 %, B grade ±0.08 %. Temperature drift B grade 2.0 typical, 8 maximum ppm/°C. Thermal hysteresis 85 ppm typical. Turn-on settling (MAX6070, 0.1 µF filter) 6 ms typical. Supply 2.7-5.5 V; quiescent 130 µA typical, 200 µA maximum at 25 °C. Output capacitor 0.1-10 µF.

Crop: `4-rework/84-U13-R19-C5.png`.

![U13, R19 and C5](4-rework/84-U13-R19-C5.png)

### Parts

| Ref | Part | Digi-Key | Stock | Note |
|---|---|---|---|---|
| U13 | Analog Devices MAX6070BAUT18+T | MAX6070BAUT18+TCT-ND | 3,016 on 2026-11-11 (`sourcing-brands/2026-11-11-margay-cold-sweep-semiconductors-agent-report.md`); not re-read today | No Würth equivalent (references are not a Würth line). Grade A (MAX6070AAUT18+T) also fits; #64 holds that choice. |
| R19 | Yageo RC0402FR-07100KL, 100 kΩ 1 % 0402 | 311-100KLRCT-ND | 4,668,266 on 2026-11-09 (`okapi-hardware-audit/sources/2026-11-09-resistor-digikey-agent-report.md`); not re-read today | Würth WRIS 0402 resistors exist (from memory); not checked at Digi-Key. |

Digi-Key refused this session's automated reads (HTTP 403 for both curl and WebFetch); every stock figure in this report is an earlier session's dated snapshot. Check stock in a browser before ordering.

### Tools

Temperature-controlled iron with a fine conical tip (about 0.4 mm), a hot-air station (or a second iron, or low-melt removal alloy such as Chip Quik SMD1), no-clean flux pen, 2 mm solder wick, 0.3-0.5 mm solder, fine tweezers, a magnifier or stereo microscope, isopropyl alcohol and a brush, a DMM.

### Steps

1. **Pick and record the board.** Write down its serial (Page 0 or the label). Look at U13 under magnification and record its top mark: ACPZ means the MAX6071 the run carried. Look for a blob joining pins 1 and 2 (the field repair).
2. **Measure R19 first, unpowered** (batteries and USB out), exactly as `docs/v3.0-as-built-checks.md` section 2 says: red probe on the Q2-gate pad (away from the USB connector), black on the 3V3 pad. Expect about 100 Ω.
3. **Remove U13.** Flux all six leads. With hot air (about 330 °C, moderate airflow, a few centimeters away, small circles) heat until all six joints are liquid, then lift the part straight up with tweezers. A second iron on the other side works too. Remove any blob from pins 1-2 with flux and wick, so pin 1's pad stands alone. Wick the six pads flat and clean them with alcohol.
4. **Check that the FILTER pad is no longer grounded:** DMM resistance from U13 pad 1 to pad 2 should not read near 0 Ω (it reads through C17, so it climbs as the capacitor charges).
5. **Fit the MAX6070.** Tin one corner pad lightly. Hold the part with the marking readable: pin 1 is then the lower-left lead. Turn it so pin 1 lands on (46.416, 21.366), the pad nearest C17 and nearest the board's right edge (crop). Tack that corner, check that all six leads sit on their pads, then solder the other five and reflow the first.
6. **Swap R19.** Flux, heat both ends with two irons (or hot air), lift the 100 Ω off. Wick the pads. Measure the new 100 kΩ on the meter before placing it (0402 resistors carry no marking). Tin one pad, tack the part, solder the other end.
7. Clean the flux, look for bridges under magnification.

### Risks

- A reversed U13 (pin 1 on the wrong corner) puts 3V3_AUX on VREF and GND on IN; it would likely damage the part or load 3V3_AUX. Check orientation before soldering the second lead.
- Hot air lifts or moves the 0402s beside U13 (C17, C18, R19). Shield them with Kapton tape or a small air nozzle.
- A blob left on pins 1-2 grounds FILTER. The datasheet permits only a capacitor or an open pin there; what a grounded FILTER does is not stated (abs-max allows 0 V on FILTER, so it is unlikely to damage the part). **Measurement:** step 4 above. **Interpretation:** it would probably disable the filter or the reference; do not test it.

### Bench check that decides pass or fail

The issue's four checks, with expected values from the datasheet, plus one I add (marked).

| # | Measurement | How | Expected | Source of the expected value |
|---|---|---|---|---|
| 1 | U13 top mark | magnifier | ACPI | 19-6355 Rev 8, ordering table |
| 2 | VREF, room temperature | DMM from J3 pin 6 (VREF) to J3 pin 1 (GND), board awake with 3V3_AUX on | 1.800 V; the part's tolerance is 1.7986-1.8014 V (±0.08 %) | 19-6355, AUT18 electrical characteristics |
| 3 | R19, unpowered | DMM, red on the gate pad | 100 kΩ ±1 % (99-101 kΩ) | RC0402FR-07100KL is a 1 % part |
| 4 | Voltage across R19 on USB | DMM across R19's pads, USB in, battery out | about 3.3 V (Q3 holds the gate end at 0 V, so all of 3V3 sits across R19): 33 µA. With USB out it reads near 0 V | Ohm's law on the netlist; issue #84 step 2 |
| 5 | 3V3_FTDI on USB | DMM on Q2 pin 3 (39.108, 20.066) | about 3.3 V, the same as 3V3: Q2 still turns on with the weaker pull-up | netlist (Q2 source on 3V3, drain on 3V3_FTDI) |
| 6 | Program and log | upload a sketch over USB, log ten rows to the card | rows on the card at the set interval | issue #84 step 3 |
| 7 | Sleep current on battery | same meter and method as the 2026-11-04 reading | near 1.6 µA. U13 and R19 are both unpowered in battery sleep (3V3_AUX off; R19 only draws while USB pulls N$6 low), so the rework should not move it | issue #84 step 4; netlist |
| 8 (**added**) | VREF in the cold | J3 pin 6 to pin 1 with the board in a freezer at about −18 °C for at least 30 min, awake | 1.800 V within the meter's accuracy; the datasheet's worst case over 43 °C below 25 °C is 8 ppm/°C × 43 = 344 ppm, 0.62 mV. The MAX6071 fault this rework removes **only showed in the cold** (#44: output "collapses to ~900 mV below approximately −10 °C to −20 °C"), so a room-temperature reading cannot confirm it is gone | 19-6355 drift spec; #44 |

**Proposal (a threshold I chose):** pass check 2 and 8 at 1.795-1.805 V. The part is far tighter, but a handheld DMM's 2 V range is often ±0.1-0.5 % (UNVERIFIED for Andy's meter), so the band is set by the meter, not the part. Pass check 7 if the reading is within the run-to-run scatter of the same meter. Andy chooses.

A self-logging option for check 8: a short wire on the screw terminals from J3 pin 6 (VREF) to J3 pin 5 (AX) lets the MCP3421 log VREF with every row through the freezer run. Remove it afterward.

Record the results in the table in `docs/v3.0-as-built-checks.md` with the serial, as #84 asks. The cold check can ride on the #69 freezer run (section 4).

---

## 2. #61: a bodge wire from the TPL5010's WAKE to PA7

### What the files say

- **U3 (TPL5010, SOT-23-6 "DDC") at (40.894, 2.159), rotated 90°, near the bottom edge right of center.** Pin 5 WAKE: pad (39.544, 2.159), top, **no net**. It is the middle lead of the edge that faces the coin cell. Pin 4 DONE (WD_HOLD) is above it at (39.544, 3.109); pin 6 RSTn (RST) below it at (39.544, 1.209). Pins 1-3 (3V3, GND, DELAY to R10) face the other way at x = 42.244. Verified (brd).
- **U1 (ATmega1284P, 44-pin QFN, 0.5 mm pitch) pin 30 = PA7: pad (14.748, 23.010), top, no net.** It is on the package edge that faces the USB connector. Pin 29 beside it (15.248, 23.010) is AREF, **on 3V3**; pin 31 (14.248, 23.010) is PA6, no net. The pad is 0.3 mm wide and 0.7 mm long; the package body edge sits at y = 23.185 (19.685 + 3.5 mm), so only about 0.18 mm of each pad's toe lies outside the body. Verified (brd; the body size is the 7 × 7 mm MLF44 from the footprint name, from memory). The pin numbering agrees with the nets: pin 25 is 3V3_AUX_CTRL (PC6), 26 WD_HOLD (PC7), 33 LOG_INT (PA4), 34 VREF (PA3), 42 RTC_INT (PB2).
- The straight-line distance is 32.4 mm (matches the issue).
- R10 at (41.148, 4.496), 0603: pad 1 GND, pad 2 DELAY (N$2). Value **130 kΩ on the 2023 run** (both BoMs, RC0603FR-07130KL). Verified.
- **TPL5010** (TI SNAS651A, revised September 2018, read this session): WAKE is a logic output with VOH = VDD − 0.3 V at 100 µA and VOL = 0.3 V at 100 µA (push-pull, not open drain; RSTn is the open-drain pin). WAKE is "normally low" and pulses high for tWAKE = 20 ms. "If the DONE signal is received when the WAKE is still high, the WAKE will go low as soon as the DONE is recognized" (§8.3.2). The WAKE pulse is not sent "at the beginning of the first cycle or if in the previous interval the DONE has not been received" (§8.3.1). RSTn pulse 320 ms. Interval accuracy ±0.6 % excluding the resistor.
- **Periods, from Equation 1 and Table 1 of SNAS651A, computed this session:** 130 kΩ (set 5): 3943 s nominal, 3854-4033 s for ±1 %. 57.6 kΩ (set 4, the v3.1 value in #61's comment): 604 s nominal, 590-618 s for ±1 % (586-622 s with ±0.6 % added, as the issue states).
- **The firmware today** (NW_Logger 000ffce; Margay_Library 63bbec9; read this session):
  - `resetWDT()` pulses D23 (PC7, DONE) high for 5 µs. `run()` calls it after an alarm row, a button row, a tip count and the first row. Nothing else feeds the watchdog.
  - `ISR(PCINT0_vect)` sets `manualLog = true` on any Port A change. `attachLoggerInterrupts()` enables only PA4 (D28, the log button) in PCMSK0.
  - `wdtSeconds = 3853` on v3.0 (`Margay.cpp` line 60). Page 1 register 0x30 overrides it, but only when nonzero (`if (wdt) wdtSeconds = wdt;`, line 213), so the override cannot switch the ceiling off. `wdtSeconds` is a public member of `NW_Logger` (declared under `public:`, `NW_Logger.h` line 310).
  - `nwScheduleHolds()` refuses an interval when interval + cycle ≥ wdtSeconds, and `nwLengthenStep()` only lengthens. On a v3.0 board 3600 s holds; the next legible step, 7200 s, fails, and so does every longer one, so **a v3.0 board asked for 2 h raises NW_MSG_NO_SCHEDULE**. That is the cap the test must show gone.

Crops: `4-rework/61-U3-WAKE.png`, `4-rework/61-U1-PA7.png`, `4-rework/61-route.png`.

![U3 WAKE](4-rework/61-U3-WAKE.png)
![U1 PA7](4-rework/61-U1-PA7.png)
![The two ends](4-rework/61-route.png)

### Two ways to make the connection

| | A: WAKE to PA7 (the v3.1 pin) | B: WAKE to J2 pin 6 (GPIO_EXT_D0 = PB3) |
|---|---|---|
| Far end | U1 pin 30 toe, 0.18 mm of exposed copper, 0.5 mm pitch, pin 29 (3V3) beside it | the J2 screw terminal at (3.302, 16.129): clamp the wire under the screw |
| Skill | advanced: fine magnet wire on a QFN toe under a microscope | beginner: one joint, on U3's gull-wing lead |
| Firmware | the v3.1 firmware as planned: PCINT7, the existing PCINT0 vector | a test variant: PCINT11 in PCMSK1 and `ISR(PCINT1_vect)` (PB3 is PCINT11, ATmega1284P datasheet, from memory) |
| What it tests | the exact v3.1 hardware and firmware | the heartbeat logic, the R10 change and the TPL5010 timing; not the pin |
| Costs | risk to the board | GPIO_EXT_D0 on that board is no longer free for a sensor; the wire leaves the board, so tie it down |

**Proposal:** B on two or three boards first (it settles the firmware and the timing), then A on one board for the exact v3.1 pin. Andy's call.

### Optional: R10 to 57.6 kΩ at the same time

With R10 at 130 kΩ, showing that the cap is gone needs an interval longer than 3943 s, which means 2 h rows and a day-long run. Fitting 57.6 kΩ (the v3.1 value from #61's comment) makes the board identical to v3.1 and shortens the period to 604 s, so a 30 min interval already exceeds it and the test takes hours. It is an 0603 swap, the easiest joint on this list. Andy's call; the test below covers both.

### Parts

| Item | Part | Digi-Key | Stock |
|---|---|---|---|
| R10 (optional) | Panasonic ERJ-3EKF5762V, 57.6 kΩ 1 % 0603, AEC-Q200 | P57.6KHCT-ND | not retrieved (403) |
| R10 alternate | Stackpole RMCF0603FT57K6 | 738-RMCF0603FT57K6CT-ND | not retrieved (403) |
| Wire, route B and the long run of route A | 30 AWG Kynar wire-wrap wire | not looked up (403); any 30 AWG wire-wrap spool | – |
| Wire, route A's QFN end | 0.1-0.15 mm (38-34 AWG) solderable enameled (polyurethane) magnet wire | not looked up | – |
| Tie-down | Kapton tape; UV-curing solder mask or a dot of epoxy | not looked up | – |

Digi-Key numbers above are from issue #61's comment (verified as text there), not re-read at Digi-Key.

### Steps, route B (beginner)

1. Board unpowered. Flux U3 pin 5 (the middle lead on the coin-cell side; crop `61-U3-WAKE.png`).
2. Strip 2 mm of a 30 AWG wire and tin it. Lay the tinned end along the outer half (the toe) of pin 5, parallel to the lead, and touch with the iron for about 1 s. The joint must not touch pin 4 (DONE) or pin 6 (RST); they sit 0.95 mm away on either side.
3. Run the wire to J2 pin 6, flat to the board, around parts rather than over them, and tape it down every 10 mm. Put a dot of epoxy or UV mask near U3 so a tug on the wire cannot tear the lead.
4. Clamp the stripped far end under J2 pin 6's screw.
5. **Check before power:** DMM continuity from U3 pin 5 to J2 pin 6 (beeps). Resistance from that net to GND (ISP1 pin 6) and to 3V3 (ISP1 pin 2): not near 0 Ω. Resistance from U3 pin 5 to pin 4 and to pin 6: not near 0 Ω.

### Steps, route A (advanced)

1. As B for U3's end, but use a 30 AWG run that ends about 3 mm short of U1, and tape it.
2. Join a 5 mm length of the fine magnet wire to the end of the 30 AWG wire. Burn the enamel off its tip with a blob of solder on the iron (polyurethane enamel strips at about 380 °C).
3. Flux pin 30's toe. Under the microscope, lay the tinned tip along pin 30's axis (perpendicular to the package edge) on the exposed toe, and touch it with a clean, barely-tinned tip for under 1 s.
4. **Check before power:** continuity U3 pin 5 to U1 pin 30; and **no continuity from that net to 3V3** (pin 29 is AREF on 3V3, 0.5 mm away). Pin 31 (PA6) is on no net, so a bridge to it is harmless, but remove it anyway.
5. Fix the fine wire with a dot of UV mask; it breaks easily.

### Risks

- **A bridge to pin 29 shorts WAKE to 3V3.** WAKE sits low between pulses, and its output is only specified to 1 mA (SNAS651A, VOL), so a dead short could damage U3. The step 4 check prevents it.
- QFN toe joints are weak and the pad can lift; route A may cost the board's PA7.
- Heat on U3 can disturb pins 4 and 6, which carry the watchdog itself. After any work there, check that DONE and RST still reach U1 (continuity U3 pin 4 to U1 pin 26; U3 pin 6 to ISP1 pin 5).
- **Firmware must never enable PA7's internal pull-up.** WAKE drives the pin, and a pull-up against a low WAKE draws current all night. The ATmega's pull-up is 20-50 kΩ (from memory, to check in DS40002070B), so 66-165 µA at 3.3 V, roughly 40-100 times the 1.6 µA sleep current. The sleep-current check below catches it.

### Firmware change needed for the test (not made here: firmware is read-only for this check)

A test branch of NW_Logger, after #61's comment, items 2, 3 and 5:

1. Enable PA7 in PCMSK0 beside PA4 (route A), or PB3 in PCMSK1 plus a `PCINT1_vect` handler (route B). PA7 or PB3 stays a plain input.
2. In the handler, read the pins: WAKE high sets a `heartbeat` flag; the button pin low sets `manualLog`. The handler sets flags and does nothing else, **and never pulses DONE**.
3. In `run()`, on `heartbeat`: power 3V3_AUX only long enough to read the clock. No answer: do not feed. Scheduled instant passed: log the row. Re-arm alarms if they are not where the schedule says. Then `resetWDT()`, rail off, sleep.
4. Lift the interval ceiling on this board: `logger.wdtSeconds = 0;` in the test sketch after `begin()` (public member; the Page 1 override cannot set 0). The library's own version will key this on the hardware version in Page 0, as #61 says.
5. A debug command that enters `while(1);` with interrupts on (the hang the watchdog exists for), and one that skips arming the next alarm once (a missed alarm).

### The test that decides pass or fail

Instruments: a logic analyzer or a two-channel scope on WAKE (U3 pin 5) and RST (ISP1 pin 5), and DONE (U3 pin 4) if a third channel exists; ground at ISP1 pin 6. The board on a battery pack. An SD card, read afterwards.

The expected values below assume R10 = 57.6 kΩ. With 130 kΩ, replace 604 s by 3943 s and use 2 h and 3 h intervals.

| Step | Firmware | Interval | Duration | Expected (pass) | Source |
|---|---|---|---|---|---|
| T1, the control | today's library, unchanged | 1800 s | 2 h | **fails**: RST pulses low for about 320 ms within 1-2 periods (586-1244 s) of the last feed, and each reset starts a new log file. WAKE pulses appear only after intervals in which DONE arrived | SNAS651A §8.3.1, §8.3.3, tRSTn; library code |
| T1 also answers #61's open question | same | same | 5 resets | time from the last DONE to each RST: always about one period means the deadline restarts with each feed; spread between one and two periods means fixed interval boundaries | #61 |
| T2, the fix | heartbeat test branch | 1800 s, then 3600 s, then 7200 s | 24 h | (1) no RST pulse after power-up; (2) a WAKE pulse every 586-622 s; (3) each WAKE shorter than 20 ms, because DONE ends it early (§8.3.2), which shows the heartbeat was answered; (4) rows on the grid at every interval, no missing and no extra rows (the heartbeat writes none); (5) one log file; (6) 7200 s accepted, where today's library raises NO_SCHEDULE | SNAS651A; #61 |
| T3, hang | heartbeat branch, `while(1)` command | – | 3 tries | reset within 586-1244 s each time: the handler does not feed a hung board | #61's "must never pulse DONE" |
| T4, missed alarm | heartbeat branch, skip-one-alarm command | 1800 s | 2 tries | the missed row is written late by the next heartbeat (within one period) and the schedule continues | #61 table |
| T5, sleep current | heartbeat branch | – | – | between heartbeats, the same as an unmodified board (about 1.6 µA); a pull-up left on PA7 would read tens of µA higher | 2026-11-04 measurement; see Risks |

T1 failing and T2 passing on the same board is the evidence: the regression test shown to fail without the fix. #61's comment also asks for the heartbeat's charge (integrate one heartbeat wake's current on the scope); that needs a current shunt and is optional here.

---

## 3. #67 and #68: can they be done by hand, and what would they show?

### #67: C5 (0.1 µF) from VUSB to the FT231X's VCC

**Can it be done by hand on a 2023 board?** Yes, intermediate skill, as an **added** capacitor first (then C5 removed, to match v3.1).

- The FT231X's VCC is U2 pin 12 at (26.44, 27.368), net N$7, which also holds D1's cathode (29.189, 26.543). Pin 13 beside it (25.94, 27.368) is GND. Verified (brd).
- U2 is a 0.5 mm-pitch QFN-20; an 0402 laid along the pin row would also touch pin 14 (TX_LED), so it cannot go across pins 12 and 13. The nearest roomy GND is C9 pad 2 at (26.782, 29.083), 1.75 mm from pin 12. Verified (brd, nearest-GND search). The other routes: GND vias are 7.6 mm or more away (the board has no ground pour; GND is tracks).
- The rework: an 0402 0.1 µF with one end soldered to D1's cathode pad (the end away from D1's body) or to U2 pin 12's toe, and a 5 mm magnet-wire jumper from its other end to C9 pad 2. Then lift C5 off VUSB (47.117, 23.876; crop `84-U13-R19-C5.png`), two irons, 0402.

**What it would show.** Measurement: the FT231X VCC pin's high-frequency noise, scoped right at the new capacitor with a spring ground clip (not the long ground lead), during a USB data burst (for example a serial dump of the card), before and after. Also that the board still enumerates and uploads. **Interpretation (hypothesis):** the 50 boards work without it, so the likely result is a smaller noise peak and no behavior change. It confirms the change is harmless and quantifies the gain; it cannot show a field benefit. FTDI's reference circuit asks for 100 nF at VCC (FT_000565 v1.4 §6.1, per #67; not re-read here). VUSB keeps C6 (10 µF) and C11 (0.1 µF) when C5 comes off, so removing C5 changes the VUSB ramp by about 1 % (#67's own reasoning).

Part: Murata GCM155R71C104KA55D, Digi-Key 490-4759-1-ND (Active per `sourcing-brands/2026-11-11-margay-cold-sweep-connectors-fields-agent-report.md`; stock not retrieved). Würth alternate: a WCAP-CSGP 0.1 µF 16 V X7R 0402 exists (from memory); its number and stock were not retrieved.

### #68: C15 (3V3_AUX) from 10 µF 0805 to 4.7 µF 0603

**Can it be done by hand?** Yes, beginner skill. C15 sits at (31.115, 13.716), 0805, vertical, beside U7 (crop `68-71-73-U7-C15.png`). An 0603 (1.6 mm long) spans an 0805 land: the pads are 1.3 mm long at 1.9 mm centers, leaving a 0.6 mm gap, and each 0603 end lands on its pad. Remove the 0805 with two irons or hot air, wick, place the 0603.

**What it would show.** This is the measurement #68 leaves open ("whether the SD card's write current steps on 3V3_AUX want more than 3.6 µF effective").
- Scope 3V3_AUX at C15 (DC-coupled, 50 mV/div with the offset at 3.3 V, or AC-coupled), probe ground on C15's ground pad with a spring tip. Trigger on SD_CS falling (J1 pin 1, on the bottom at (26.433, 4.584)) during a run of row writes, single-shot.
- Record the lowest 3V3_AUX and the ringing, **first with the 10 µF part** (the baseline), then with the 4.7 µF part, same board, same card, same sketch.
- Datasheet facts: the TPS7A05 is stable with COUT 0.47-22 µF (SBVS254D, Recommended Operating Conditions, read this session), which 4.7 µF meets. The DS3231M on 3V3_AUX switches to VBAT below VPF, 2.45-2.70 V (19-5312 Rev 5, read). The SD card's minimum supply is 2.7 V (SD Physical Layer specification, from memory).
- **Proposal (threshold I chose):** pass if 3V3_AUX stays above 3.0 V through every write with the 4.7 µF part. That keeps a 0.3 V margin above both the SD card's minimum and the clock's highest power-fail threshold. Andy chooses.

Parts: Murata GRT188R61C475KE13J, Digi-Key 490-GRT188R61C475KE13JCT-ND; ALT Taiyo Yuden EMK107ABJ475KA-T, 587-2786-1-ND (both from #68's comment; stock not retrieved). Würth WCAP-CSGP 4.7 µF 0603: exists in the series (from memory); not checked.

**Do #53 at the same time:** the same scope setup measured at J1 pin 4 (VDD, bottom, (18.933, 4.584)) shows how much the SD card's own pin sags against C15. J1 pin 3 (GND) is 2.5 mm away, so a 1206 capacitor bridges pins 3 and 4 directly, or an 0603 with a short wire. Tacking a 4.7 µF there and repeating the capture shows whether #53's local capacitor earns its place.

---

## 4. #69: the cold-clock experiment

### What the files say

- The failure (Jonas Eschenfelder, SFU, July-August 2024; Andy's account, 2026-11-10): clocks reset to **1 January 2000**, on battery, in the cold (by Andy's recollection near −20 °C; Jonas's email said "around 0" at setup); a warmer (new) coin cell cured it; powering the logger through its USB cable from the same D cells cured it. 2000-01-01 is the DS3231M's power-on reset, so the clock lost both VCC and VBAT (`margay-rtc-cold.md`, verified there against `Margay.cpp`).
- The working diagnosis (#69 comment, 2026-11-10): the clock rides on the coin cell through every sleep in both modes, because the firmware switches 3V3_AUX off; on battery only, U8 also drops U7's input at every sleep. Below 15 °C, the TPS7A05 asks for at least 10 ms on IN and 100 µs on EN when ramping down (SBVS254D §8.1.3, read this session: faster, "the next startup may exhibit a partial startup, shutoff, followed by a normal soft-start startup"; EN delay "up to 130 ms" per the study). A partial start hands the clock to VCC and back onto a cold cell. Nothing has been measured.
- DS3231M (19-5312 Rev 5, read this session): VBAT 2.3-5.5 V; VPF 2.45-2.70 V; tVCCF (VCC fall, VPF max to VPF min) at least 300 µs; temperature conversion 575 µA (650 µA at VBAT max) for 10 ms every 10 s on VBAT; tOSF (oscillator stopped long enough to set OSF) 125-200 ms; any pin −0.3 to +6.0 V.
- 2023 board: VCOIN+ (the clock's VBAT) joins only BT1's two spring tabs (25.527, 5.588) and (10.287, 5.588), C19 pad 1 (9.51, 1.397, 0.1 µF) and RTC1 pin 6 (27.432, 16.389). No C20, no D4. Verified (brd). Crop `69-70-VCOIN.png`.
- **Brown-out fuse:** `Arduino_Boards/NorthernWidgetAVR/boards.txt` now sets NW1284p extended fuses to **0xFD** (brown-out at 2.7 V), changed from 0xFE (1.8 V) in commit 96e6d42 (verified in git). A fuse changes only when a bootloader is burned, so boards bootloaded before that commit still carry 0xFE. #69's candidate 6 (brown-out at 1.8 V) therefore differs board to board, and the fuse is a variable to read on each board, not assume.

![VCOIN+](4-rework/69-70-VCOIN.png)

### The candidate causes, and the variable that separates each

From #69 and the blind adjudication (`okapi-hardware-audit/sources/2026-11-10-jonas-cold-adjudication.md`), ordered by that ranking. Each row names the one thing to change, holding everything else fixed.

| Cause | Change only this | If the cause is real |
|---|---|---|
| (a) Cold cell sags under conversion pulses | the cell's temperature: the same cell on 30 cm leads, outside the freezer, while the board is cold | failures stop with a warm cell |
| (b) TPS7A05 IN ramp (battery path only) | firmware variant that keeps `powerOB(ON)` through sleep (U8 on, so U7's input stays up) | failures stop; costs about 450 µA in the dividers (`margay-rtc-cold.md`) |
| (c) TPS7A05 EN ramp (both paths) | #71's RC on U7 EN (rework below) | failures fall; with (b) together they should stop |
| (d) Any VCC handover at all | firmware variant that keeps `powerAux(ON)` through sleep (the clock never leaves VCC) | failures stop; costs the 3V3_AUX loads, which include U13's 130 µA typical |
| (e) Cell carries the clock at all | #70's network on VCOIN+ (rework below): VBAT fed from 3V3 through D4 | failures stop: the fix to confirm |
| (f) Pack sag or brown-out | fuse 0xFE against 0xFD (read with avrdude, rewrite on half), and a fresh pack against a part-used one | failures follow the fuse or the pack |
| (g) Holder contact | tap and flex test at room temperature (#69 bench step 2); in the freezer, open and close the holder on half the boards without changing the cell | failures follow the reseat |
| (h) Moisture | every board in a sealed bag with desiccant; then, only if nothing else explains, one run without | failures appear only unbagged |
| (i) USB path | the USB splice (VBUS from the same pack type through a cut USB cable to J4) | the documented cure; it is the comparison arm |

### Phase 0: at room temperature (from #69, cheap and first)

Run #69's room-temperature checklist (1)-(6) on one board. It needs no freezer, and three of its readings set up Phase 2: the fuse (6), the 3V3_AUX start delay at wake on battery and on USB (4), and VBAT on a scope across a conversion with the bench supply through 100 Ω standing in for a cold cell (3).

### Phase 1: reproduce the failure

- **Boards: 6** (proposal). 3 on J3 with their own 3 × alkaline packs (lithium is not allowed on Margay, Andy 2026-11-10), 3 on the USB splice from the same type of pack. All in the freezer, packs too, since a cold pack is part of the battery path.
- **Same cell lot:** new Panasonic-type CR1220s from one box, voltage recorded at fitting. **Same firmware:** the build Jonas ran if known (open question); otherwise the 2024 library (`Margay_Library-Wickert-Local-cached20241227`), since the current library may differ in sleep sequence. **Same card type.**
- **Interval: 1 min** (proposal), to give each board about 1,440 sleep-wake handovers a day; the field interval is unknown.
- **Temperature:** a household freezer at its coldest (about −18 °C, to measure), with an independent temperature logger beside the boards. The freezer cycles a few degrees; the logger records it.
- **Duration:** 48 h (proposal).
- **Scope wires on one J3 board:** thin wires out through the door seal from 3V3_AUX (C15 pad 1, (31.115, 14.666)), VMAIN (C13 pad 1, (36.234, 13.97)), VCOIN+ (C19 pad 1, (9.51, 1.397)) and U7 EN (pin 3, (34.732, 12.366)), ground at ISP1 pin 6. Single-shot captures at 20, 0, −10 and −18 °C on the board's way down:
  - EN fall time at sleep (rule: at least 100 µs below 15 °C).
  - VMAIN fall time at sleep (rule: at least 10 ms below 15 °C).
  - 3V3_AUX start after EN rises at wake (tSTR 1.5-2.8 ms, SBVS254D; a start delayed tens of ms or a start-stop-start is the predicted fault).
  - VCOIN+ minimum through a conversion and through each handover (must stay at or above 2.3 V).

### What to log, every row, every board

1. The clock's time and date as read (the 2000-01-01 signature).
2. The clock's OSF bit (status register 0x0F, bit 7), read at each wake and written to the row. This needs a small firmware addition; OSF catches an oscillator stop of 125-200 ms or more even when the date survives, so it is a more sensitive signal than the date.
3. The clock's own temperature register and the BME280 temperature (board temperature, free).
4. Battery voltage (BAT_SENSE).
5. VREF (the #84 cold check, if the J3 pin 6 to pin 5 jumper is fitted).
6. Resets: a reset starts a new log file, so the file count per board; the TPL5010's resets are visible this way as well.

At retrieval: the difference between each board's clock and a reference (a phone's network time) at the moment the board is taken out.

### Pass and fail criteria (all proposals; Andy decides)

- **A clock failure** is any row with the date 2000-01-01, or OSF = 1, or a clock off the reference by more than 2 s at retrieval.
- **Reproduced:** at least one failure on the J3 boards and none on the USB boards in the same run. If no board fails at −18 °C in 48 h, raise the stress one step at a time: (1) part-used cells (measure their voltage under a 1 kΩ load first), (2) a 10 s interval, (3) a colder chamber if one is at hand. If USB boards fail too, the USB cure is not reproduced and the coin cell becomes the leading cause.
- **A variant cures a cause** if it shows no failures over at least three times the board-hours in which each concurrent control board failed once (the rule of three: no events in n trials puts the 95 % upper bound at about 3/n).

### Phase 2: one variable at a time

Every run keeps **3 control boards** (J3, unchanged) in the same freezer at the same time, because the freezer's temperature and the packs' state differ between runs. Each variant gets 3 boards (proposal). In order of cost:

1. Warm cell on leads (a) and the reseat-only boards (g): no soldering.
2. Firmware variants (b) and (d), and the fuse (f): no soldering.
3. #71's RC on EN (c): the rework in section 5.
4. #70's network (e): the rework in section 5. This is the fix, and its run doubles as its confirmation.
5. #66's LM66100 breakout (section 5) is the hardware form of (b) and also takes the IN ramp away; run it if (b) alone cures.

Reading the outcome (interpretation, to test): (a) alone curing points at the cell; (b), (c) or (d) curing while (a) does not points at the regulator's ramp-down and the handovers; (e) should cure in either case, which is why it is the fix and why it cannot by itself say which cause was real.

### Practical notes

- Bag the boards before taking them out, and let them warm in the bag before opening, or condensation wets them.
- Alkaline packs lose capacity in the cold; record pack voltage at start and end.
- Use separate SD cards per board, labeled with the serial.

---

## 5. v4.0.0 changes: which can be tried on a 2023 board, and what each would prove

All 22 issues on the v4.0.0 milestone (20 open, 2 closed) were listed this session; the bodies named in "Sources checked" were read.

### Can be tried by rework or a small breakout

#### #66: two LM66100 ideal diodes in place of U9/U10 (breakout)

- **Location:** U9 (TPS2104, SOT-23-5) at (35.179, 17.653): pin 3 IN2 = VUSB (33.829, 16.703), pin 4 OUT = VMAIN (36.529, 16.703), pin 5 IN1 = VBAT_SW (36.529, 18.603), pin 1 EN (from U10). VBAT+ is reachable at the via (35.2806, 18.3388), the via (37.3027, 11.7475), or J3 pin 4 (screw). VMAIN at C13 pad 1. Verified (brd). Crop `66-U9-U10.png`.
- **Rework:** remove U9 (hot air; SOT-23-5). Build the #66 circuit on a small board: two LM66100 on SC-70-6 adapters, U_A VIN from VUSB (U9 pad 3), U_B VIN from VBAT+ (J3 pin 4 or the via), both outputs joined as VSYS and wired to U9 pad 4 (VMAIN). CE_A to VBAT+ through 10 kΩ, ST_A pulled up through 10 kΩ, CE_B from ST_A through 10 kΩ, and two 100 µF 1206 on VSYS (#66). U10 stays, now driving nothing. Optional: a TPS22917 ahead of U_A with its 0.1 µF CT capacitor (#66 comment) to measure USB inrush.
- **What it proves** (measurements, with the datasheet or issue figure each is judged against):
  1. **The handover at USB unplug** with a pack in: scope VUSB, VMAIN (C13) and 3V3_AUX (C15), trigger on VUSB falling. Today 3V3_AUX drops out (#66, `margay-vmain-switchover.md`: U9 changes over near 2 V). With the breakout, VSYS should stay above the TPS7A05's 3.512 V floor (#66) and 3V3_AUX at 3.3 V.
  2. **USB carries the load** when it clears the pack by the LM66100's turn-on margin (VON, VCE − VIN, −250 to −80 mV; VOFF 0 to 80 mV; SLVSEZ8A, read this session): pack current near 0 with USB in.
  3. **Sleep current** rises by about 0.46 µA typical (#66); measure.
  4. **VSYS stays live in sleep**, which removes the IN-ramp half of #69's cause on this board: it becomes variant (b) of Phase 2 in hardware.
  5. With the TPS22917: the attach charge into VBUS, against USB 2.0's limit (about 50 µC, #66 comment). Needs a current shunt and a scope.
- **What it cannot prove:** that USB powers the whole board. U6 (the core 3V3 regulator) takes its input from **VBAT+** on this board (U6 pin 4 at (37.099, 10.729), verified), not from VMAIN, so the core still runs from the pack or, with no pack, from the FT231X through Q2. Feeding U6 from VSYS would need U6 pin 4 lifted (SC-70-5, 0.65 mm pitch), which is advanced. Also not provable: the FT231X 3V3OUT change (#66 open item 2) and layout.

Parts (Digi-Key, earlier snapshots): TI LM66100DCKR, 296-53541-1-ND, 386 in stock on 2026-11-09 (`okapi-hardware-audit/sources/2026-11-09-usb-inrush-options-agent-report.md`; thin); Murata GRM31CR61A107MEA8L, 873,508 on 2026-11-08 (`capacitors.md`); TPS22917DBVR (stock not retrieved); Yageo RC0402FR-0710KL 10 kΩ, 311-10.0KLRCT-ND (from the BoM). SC-70-6 to DIP adapters: not looked up (403).

#### #70: clock on main power, coin cell as buffered backup (breakout on VCOIN+)

- **No trace cut is needed.** Leave BT1 empty and feed VCOIN+ from outside: solder a wire to a BT1 spring tab ((25.527, 5.588) or (10.287, 5.588)) or to C19 pad 1 (9.51, 1.397).
- **Breakout:** D4 (BAT43WS) from 3V3 (ISP1 pin 2, clip or wire) to node VBAT; the coin cell in a separate holder, through a second BAT43WS and 1 kΩ in series, to VBAT; 100 µF 1206 from VBAT to GND (ISP1 pin 6). This is #70's change 1-3. Crop `69-70-VCOIN.png`.
- **What it proves:**
  1. With a pack in: VBAT near 3.3 V less D4's drop, and the coin cell supplies nothing (a µA meter in series with the cell reads about the reverse leakage of the second diode).
  2. **The #70 to-do:** VBAT current with the pack out, which bounds the 100 µF part's leakage (the worst case of about 6 µA in #70 is UNVERIFIED).
  3. In the freezer, Phase 2 variant (e): no clock failures; with the pack pulled at −18 °C, VBAT droops about 0.115 V per conversion (the study's estimate, `margay-rtc-cold.md`) and OSF stays 0.
- **What it cannot prove:** the v4 placement and the parasitics of the long wires (harmless at these µA currents).

Parts: Diodes BAT43WS-7-F (BAT43WS-FDICT-ND; **0 stock** at Digi-Key per `sourcing-brands/2026-11-11-margay-cold-sweep-semiconductors-agent-report.md`), or Vishay BAT43WS-E3-08 (112-BAT43WS-E3-08CT-ND, 80,141 on 2026-11-11, same report); Yageo RC0402FR-071KL 1 kΩ (311-1.00KLRCT-ND per `docs/v3.0-as-built-checks.md`; stock not retrieved); GRM31CR61A107MEA8L (above); a spare BAT-HLD-012-SMT holder (Digi-Key BAT-HLD-012-SMT-ND, from the BoM; note #74: rated −30 °C and obsolete, which matters for a cold run, so keep the backup cell's holder outside the freezer or accept the rating).

#### #71: RC on U7 EN (lifted pin)

- **Location:** U7 (TPS7A0533, SOT-23-5) at (33.782, 13.716): pin 1 IN = VMAIN (32.832, 12.366), pin 2 GND (33.782, 12.366), pin 3 EN (34.732, 12.366), pin 5 OUT = 3V3_AUX (32.832, 15.066). The net 3V3_AUX_CTRL joins only U1 pin 25 and U7 pin 3, through vias at (21.082, 24.678) and (35.56, 11.557). Verified (brd). Crop `68-71-73-U7-C15.png`.
- **Rework:** heat U7 pin 3 and lift it with a pointed tool until it clears its pad by about 0.3 mm. Solder a 10 kΩ 0402 from the pad (PC6's end) up to the lifted lead, and a 0.1 µF 0402 from the lifted lead to pin 2 (GND). Intermediate skill; the lead can break.
- **What it proves:** EN falls from 3.3 V to VEN(LO) = 0.4 V in about 2.1 ms (τ = 1.0 ms; #71), 21 times the 100 µs minimum, and rises to VEN(HI) = 0.9 V in about 0.32 ms (VEN values verified, SBVS254D). In the freezer: 3V3_AUX starts within tSTR (1.5-2.8 ms) after every wake, against the up-to-130 ms delay predicted without it. It is Phase 2 variant (c).

#### #73: pull-down on U7 EN

- **Rework:** a 100 kΩ 0402 from U7 pin 3 to pin 2 (adjacent leads, 0.95 mm apart; an 0402 lies across the two toes), or at the lifted lead if #71 is fitted.
- **What it proves:** hold the reset button S1 (at (9.398, 12.192)) for 10 s and scope 3V3_AUX: 0 V with the pull-down; without it the rail's state is undefined (EN floats; TPS7A05 has no internal pull-down, #73). With #71's 0.1 µF, after PC6 lets go, EN falls to 0.4 V in about 21 ms (#73). Also confirms the 30 µA cost while awake (3.3 V / 110 kΩ). The value (100 kΩ or 1 MΩ) is still open in #73.

#### #48: pull-up on RTC_INT

- **Location:** RTC_INT via at (11.303, 18.415) and 3V3 via at (11.557, 20.066), 1.67 mm apart, both open; U1 pin 42 (RTC_INT, PB2) at (12.423, 18.185). Verified (brd). Crop `48-RTC_INT.png`.
- **Rework:** a 10 kΩ 0603 (1.6 mm long) laid between the two via rings, or an 0402 with a short wire. Beginner to intermediate.
- **What it proves:** RTC_INT is high from power-up and through reset (scope RTC_INT while powering on and while holding S1), where today it floats until `pinMode(RTCInt, INPUT_PULLUP)` runs. Sleep current is unchanged, because RTC_INT is high in sleep and the resistor carries current only while the alarm holds the line low (330 µA at 3.3 V, until the firmware clears the alarm). Pulling to 3V3 while the clock's VCC is off is within the DS3231M's ratings (any pin −0.3 to +6.0 V, 19-5312).

#### #52: 0.1 µF at the MCP3421

- **Rework:** an 0402 0.1 µF across U14 pin 5 (VDD, 3V3_AUX, (39.467, 14.478)) and pin 6 (GND, (39.467, 13.528)), adjacent leads 0.95 mm apart. Beginner to intermediate.
- **What it proves:** the standard deviation of 100 MCP3421 readings at 18 bits with AX shorted to GND at J3 (pin 5 to pin 1), before and after. A drop shows the capacitor matters; no change says the existing decoupling suffices.

#### #53: SD-card local capacitors

Covered with #68 above (J1 pins 3 and 4 on the bottom, 2.5 mm apart).

#### #72 and #55: ESD clamps (leakage only)

- **What can be tried:** a TPD4E1U06 on an SOT-23-6 adapter, wired to the J3 screw terminals (AX, VREF, GND), to measure the MCP3421 offset that its leakage adds at a 5 kΩ source, at room temperature and in the freezer. The design report says AX needs the TI part because of leakage (#72 comment: 10 nA maximum, 3.2 LSB).
- **What cannot:** an ESD rating. IEC 61000-4-2 needs an ESD generator; no claim without one (#72 says the same).

#### #57: BME280 self-heating (characterize only)

Not a rework. Log the BME280's temperature against a reference thermometer beside the board while the logger runs at 1 min and at 15 min. The difference measures how much the board heats the sensor. It informs placement on v4; it cannot test the new placement.

#### #50: two drivers on 3V3_FTDI (measure only)

Not a rework. With USB in, read 3V3 (ISP1 pin 2) and 3V3_FTDI (Q2 pin 3) with the same meter; any difference across Q2, divided by its on-resistance (DMP3099L datasheet, not read here), estimates the current one regulator pushes into the other. Small differences are within the meter's error; a scope cannot do better at DC.

### Cannot be tried on a 2023 board

| Issue | Why not |
|---|---|
| #85 board size | outline change |
| #76 FT231X replacement | different chip and footprint; a USB-UART breakout on RX/TX tests a bridge, not this board's |
| #75 terminal temperature rating | a part-rating question; a spare terminal in the freezer tests the part, not the board |
| #59 crystal distance | layout |
| #56 USB impedance | layout and stackup; needs a new board and test equipment |
| #51 AREF cut | the trace leaves a 0.5 mm-pitch QFN pin (pin 29) beside pin 30; cutting it risks the chip for a change that only protects against a firmware mistake |
| #40 SCL switching | marked wontfix |
| #29 silkscreen | cosmetic |
| #9 PG as cutoff | firmware; no rework needed (the PG pin is already wired: U6 pin 1 net PG) |
| #38, #39 | closed |

---

## Shopping list

Quantities cover the plan as written (one #84 board, three #61 boards, six-plus boards for #69, one or two of each other rework) with spares for 0402 losses. Digi-Key numbers are from the BoMs, the issues and earlier reports (each cited above). **Stock was not re-read today (Digi-Key returned 403 to automated reads); check before ordering.**

| Qty | Part | Maker | Digi-Key | Last seen stock | For |
|---|---|---|---|---|---|
| 3 | MAX6070BAUT18+T | Analog Devices | MAX6070BAUT18+TCT-ND | 3,016 (2026-11-11) | #84 |
| 10 | RC0402FR-07100KL, 100 kΩ | Yageo | 311-100KLRCT-ND | 4,668,266 (2026-11-09) | #84 R19, #73 |
| 10 | ERJ-3EKF5762V, 57.6 kΩ 0603 | Panasonic | P57.6KHCT-ND | not retrieved | #61 R10 (optional) |
| 10 | GCM155R71C104KA55D, 0.1 µF 0402 | Murata | 490-4759-1-ND | Active (2026-11-11) | #67, #71, #52 |
| 5 | GRT188R61C475KE13J, 4.7 µF 0603 | Murata | 490-GRT188R61C475KE13JCT-ND | not retrieved | #68, #53 |
| 5 | GRM31CR61A107MEA8L, 100 µF 10 V 1206 | Murata | (number not retrieved) | 873,508 (2026-11-08) | #66, #70 |
| 6 | BAT43WS-E3-08 (or BAT43WS-7-F if stocked) | Vishay | 112-BAT43WS-E3-08CT-ND | 80,141 (2026-11-11) | #70 |
| 10 | RC0402FR-071KL, 1 kΩ | Yageo | 311-1.00KLRCT-ND | not retrieved | #70 |
| 10 | RC0402FR-0710KL, 10 kΩ 0402 | Yageo | 311-10.0KLRCT-ND | not retrieved | #71, #66 |
| 5 | 10 kΩ 0603 (RC0603FR-0710KL) | Yageo | 311-10.0KHRCT-ND | not retrieved | #48 |
| 4 | LM66100DCKR | TI | 296-53541-1-ND | 386 (2026-11-09) | #66 |
| 1 | TPS22917DBVR (optional) | TI | not retrieved | not retrieved | #66 inrush |
| 6 | SC-70-6 / SOT-23-6 to DIP adapters | e.g. Chip Quik | not looked up | – | #66, #72 |
| 2 | TPD4E1U06DBVR (optional) | TI | 296-35965-1-ND (#72) | not retrieved | #72 leakage |
| 12 | CR1220, one box, Panasonic-type | Panasonic | not looked up | – | #69 |
| 1 spool | 30 AWG Kynar wire-wrap wire | any | not looked up | – | #61 |
| 1 spool | 0.1-0.15 mm polyurethane magnet wire | any | not looked up | – | #61 route A, #67 |
| – | flux pen, wick, Kapton tape, UV solder mask, freezer thermometer/logger | – | – | – | all |

Würth alternates exist in the WCAP-CSGP MLCC line for the 0.1 µF and 4.7 µF parts (from memory); I could not retrieve their numbers or stock this session. There is no Würth reference, ideal diode, Schottky or coin cell to offer.

Tools: fine-tip iron, hot-air station, flux, tweezers, stereo microscope or loupe, DMM, a scope with at least two channels and single-shot trigger (four helps for #69), a logic analyzer (cheap and enough for #61), a µA-capable meter for sleep current, avrdude and an ISP programmer to read fuses, a household freezer.

---

## Questions for Andy

1. How many 2023 boards are at hand, which serials, and which may be risked on route A (the QFN joint)? Which of them carry the U13 field-repair blob?
2. Equipment: which scope (channels, single-shot), whether a logic analyzer and a hot-air station are on the bench, and which meter took the 1.6 µA sleep reading (the pass band for check 7 depends on it).
3. #84: add the cold VREF reading (check 8) to the rc.2 confirmation?
4. #84: the VREF pass band of 1.795-1.805 V is a proposal set by a handheld meter's accuracy.
5. #61: route A (PA7, exact v3.1), route B (J2 pin 6, easy), or B first then A?
6. #61: fit R10 = 57.6 kΩ on the test board (identical to v3.1, test in hours) or keep 130 kΩ (test in days)?
7. #61 and #69: who writes the test firmware branches (heartbeat; OSF logging; `powerOB`/`powerAux` held in sleep)? Firmware is out of scope for this check.
8. #69: which firmware build ran in Jonas's loggers (2024 library or older)? And are the T0 questions to Jonas still open?
9. #69: the proposals: 6 boards in Phase 1, a 1 min interval, 48 h, the failure definition (2000-01-01, OSF, or more than 2 s off), and the rule-of-three exposure for a cure.
10. #68: the 3.0 V floor for 3V3_AUX during SD writes is a proposal.
11. #73: 100 kΩ or 1 MΩ for the test (open in the issue)?
12. #66: include the TPS22917 and an inrush measurement (needs a shunt), and is lifting U6 pin 4 to put the core on VSYS worth the risk?

---

## Findings log (appended as confirmed)

- verified (`brd.py` on `Hardware/Margay.brd`): U3 TPL5010 pin 5 (WAKE) pad at (39.544, 2.159) mm, top, no net; pin 4 WD_HOLD (39.544, 3.109); pin 6 RST (39.544, 1.209). U1 pin 30 (PA7) pad at (14.748, 23.010) mm, top, no net; neighbors pin 29 = 3V3 (AREF), pin 31 = PA6 no net.
- verified (both BoMs, 2023-03-17 and 2026-11-04): R10 = 130k RC0603FR-07130KL. Period by SNAS651A Eq. 1 set 5: 3943 s nominal, 3854-4033 s for a 1 % resistor (computed this session). 57.6 kΩ by set 4: 604 s, 590-618 s.
- verified (SNAS651A p. 4-5 and 9): WAKE is a push-pull logic output (VOH, VOL specified), normally low, 20 ms pulse (tWAKE); RSTn open drain, 320 ms pulse; DONE during WAKE ends WAKE early; no WAKE after an interval without DONE.
- verified (NW_Logger 000ffce, `src/NW_Logger.cpp`): DONE is pulsed by `resetWDT()` (5 µs on D23) after each alarm row, manual row and tip; `ISR(PCINT0_vect)` sets `manualLog` on any Port A change; `nwScheduleHolds()` refuses step + cycle >= wdtSeconds; Margay_Library 63bbec9 sets wdtSeconds = 3853 on v3.0; Page 1 register 0x30 overrides it only when nonzero; `wdtSeconds` is public.
- verified (brd): R19 at (42.342, 19.812), pad 1 3V3 (42.342, 20.462), pad 2 N$6 (42.342, 19.162); U13 at (45.466, 20.066) R180, pin 1 FILTER (46.416, 21.366) to C17, pins 5/6 VREF at y 18.766, pin 2 GND (45.466, 21.366).
- verified (MAX6070 19-6355 Rev 8): top marks ACPH/ACPI/ACPZ; B grade ±0.08 %, 8 ppm/°C max; pin 1 FILTER (MAX6070) vs GNDF (MAX6071).
- verified (#44): about 26 boards carry a solder blob on U13 pins 1-2; the MAX6071 fault showed only in the cold.
- verified (brd): C5 (47.117, 23.876) on VUSB/GND; C15 0805 (31.115, 13.716) on 3V3_AUX/GND; FT231X VCC is U2 pin 12 (26.44, 27.368) on net N$7 with D1 cathode (29.189, 26.543); U2 pin 13 GND beside it; nearest roomy GND C9 pad 2 (26.782, 29.083).
- verified (brd): VCOIN+ joins only BT1 POWER0 (25.527, 5.588), BT1 POWER1 (10.287, 5.588), C19 pad 1 and RTC1 pin 6; top copper only; there is no C20 or D4 on the 2023 board.
- verified (Gerbers): vias are open in both solder masks.
- verified (git, Arduino_Boards 96e6d42): NW1284p efuse changed from 0xFE (BOD 1.8 V) to 0xFD (2.7 V); older boards keep 0xFE until reburned.
- verified (brd): U6 (core 3V3) input is VBAT+ (pin 4), so the #66 breakout cannot put the core on USB without lifting U6 pin 4.
- verified (brd): RTC_INT via (11.303, 18.415) and 3V3 via (11.557, 20.066) are 1.67 mm apart.

## Sources checked

- `NW-Status/studies/margay-v4-checks/BRIEF.md`.
- GitHub issues, Project-Margay, read with `gh issue view --json` this session: #84, #61, #67, #68, #69 (bodies and comments); #66, #70, #71, #73, #48, #53, #52, #51, #50, #72, #55 (bodies and comments); #38, #44 (MAX6071 history); milestone lists v4.0.0 and v3.1.0.
- `Project-Margay/Hardware/Margay.brd` (Eagle 9.6.2 XML), parsed with `4-rework/brd.py` and `4-rework/nets.py`.
- `Project-Margay/Production/README.md`, `Margay_BoM_3v0_-_2023-03-17.csv`, `Margay_BoM_3v0_-_2026-11-04.csv`, `Margay_3v0.mnt` (units unclear, not used), `Margay_3v0_2023-08-01.zip` (Gerbers, unzipped to the scratchpad).
- `Project-Margay/docs/v3.0-as-built-checks.md`.
- `Margay_Library` 63bbec9 `src/Margay.cpp`; `NW_Logger` 000ffce `src/NW_Logger.cpp`, `src/NW_Logger.h`, `src/NW_Schedule.h`.
- `Arduino_Boards/NorthernWidgetAVR/boards.txt` and its git history (96e6d42).
- `NW-Status/studies/okapi-hardware-audit/margay-rtc-cold.md`, `margay-vmain-switchover.md` (first 40 lines), `DECISIONS.md` (lines 645-670), `capacitors.md` (lines 145-156).
- `NW-Status/studies/okapi-hardware-audit/sources/2026-11-10-ds3231m-datasheet-19-5312.pdf` (DS3231M 19-5312 Rev 5).
- Datasheets in the scratchpad `v4-checks/datasheets/`: `tpl5010_L.txt` (SNAS651A), `tps7a05_L.txt` (SBVS254D), `lm66100_L.txt` (SLVSEZ8A).
- MAX6070/MAX6071 datasheet, Maxim 19-6355 Rev 8: downloaded this session from https://www.farnell.com/datasheets/2719668.pdf to the scratchpad `v4-checks/datasheets/max6070.pdf`.
- Earlier stock snapshots: `okapi-hardware-audit/sources/2026-11-09-resistor-digikey-agent-report.md`, `2026-11-09-usb-inrush-options-agent-report.md`, `2026-11-10-c10-parts-lookups-agent-report.md`; `sourcing-brands/2026-11-11-margay-cold-sweep-semiconductors-agent-report.md`, `2026-11-11-margay-cold-sweep-connectors-fields-agent-report.md`.
- Other agents' files in this folder, grepped for MAX6070 only: `1a-footprints-current-board.md`, `3a-datasheet-review-power-clock.md`, `3b-datasheet-review-protection-signal.md`, `5-production-script.md`.
- **Dead ends:** Digi-Key keyword search for MAX6070BAUT18+T by curl (HTTP 403) and by WebFetch (HTTP 403), so no stock was re-read; analog.com `MAX6070-MAX6071.pdf` by curl (no connection) and WebFetch (timeout); analog.com product page by WebFetch (timeout). A web-fetch subagent for the stock table was refused by the permission system.

## Reproducing the crops

```sh
G=<unzipped Margay_3v0_2023-08-01.zip>/CAMOutputs
gerbv -x png -D 1500 -O -0.05x-0.05 -W 2.1x1.3 -B 0 -a -b '#0b3d1e' \
  -f '#000000ff' -f '#ffffffff' -f '#e8c06aff' -f '#b87333ff' -f '#9090ffff' \
  -o hi_top.png $G/DrillFiles/drill_1_16.xln $G/GerberFiles/silkscreen_top.gbr \
  $G/GerberFiles/soldermask_top.gbr $G/GerberFiles/copper_top.gbr $G/GerberFiles/profile.gbr
python3 -I 4-rework/crop.py 4-rework/spec.json   # run where hi_top.png sits; writes the PNGs named in spec.json
python3 -I 4-rework/brd.py Project-Margay/Hardware/Margay.brd U3 U1 R10   # pad coordinates and nets
```
