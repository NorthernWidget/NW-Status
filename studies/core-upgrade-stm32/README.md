# A possible STM32 core for Okapi and Margay: design points

Decided (Andy, 2026-11-25): Okapi and Margay stay on the ATmega1284P. The full decision is in `positions.md`. Use this file as the record of what an STM32 core would involve when the question is opened again.

1. The reason is supply. The STM32L4's lead times of about a year are sufficient by themselves.
2. The core changes when a reliable chip does better with limited need to change anything else.
3. Every logger changes together, in one major-version release, which keeps the loggers interoperable.
4. The ATmega1284P line keeps receiving updates under its own major version after that release.

Four agent studies of 2026-11-25 are in `sources/` (hardware, firmware, tooling, and future-proofing), each with its own citations and its own list of what it could not verify. The figures below come from those reports and were not re-checked, except where a line says "verified". Andy's positions are in `positions.md`.

## The candidate

| Board | Part | Package | Why this one |
|---|---|---|---|
| Okapi | STM32L452RET6 | LQFP-64, 0.5 mm | The pin budget closes with the MCP23018 kept, and 8 pins spare |
| Margay | STM32L452CEU6 | UFQFPN-48, 7 x 7 mm | The same body size as today's chip |

Choose the STM32L4 over the U5 and U3. The L4 reaches its low sleep current on its own regulator. The U5 and U3 reach theirs only in the SMPS order codes, which add an inductor and take four pins. One land pattern holds all three families: on LQFP-64 only pad 30 differs (PB11 on the L4, VCAP on the U5 and U3).

## Three premises that the studies corrected

1. Package. Both boards carry the ATMEGA1284P-MUR, a 44-pad no-lead part at 0.5 mm pitch (verified: `MLF44-TH` in `Okapi.kicad_pcb` and in both production BoMs). The 1284P is not the easier part to solder that this study first assumed. An STM32 at 0.5 mm pitch is no finer than today's chip.
2. Sleep current. No usable STM32 mode is lower than the AVR's.

   | Chip | Mode | Typical current | Program state |
   |---|---|---|---|
   | ATmega1284P | Power-down, watchdog off, 3 V | 0.15 µA | kept |
   | STM32L433 | Stop 2, 3 V | 1.06 µA | kept |
   | STM32L452 | Stop 2, 3 V | 2.05 µA | kept |
   | STM32L452 | Standby | 0.125 µA | lost (the program restarts) |

   The logger keeps its file number, interval, and counters in RAM across sleep, which holds it to Stop 2 unless the firmware is restructured. At 85 °C the L452 in Stop 2 draws 19.5 µA. No table gives a figure at −40 °C.
3. USB mass storage. The STM32duino core offers USB serial and HID only. Presenting the SD card to a computer as a drive is not available from it.

## What would change

Hardware, Okapi:
1. Removed: the FT231X and its passives, the 8 MHz crystal and its capacitors, and the ISP header.
2. Added: the STM32 and its decoupling, USB ESD protection (ST names the USBLC6-2SC6), a VBUS divider, an SWD header, and a BOOT0 line.
3. Kept: the MCP23018. Absorbing it needs a 100-pad part.
4. BoM, with the L452RET6: $1.36 lower at single-unit prices.
5. Board area: about 144 mm² for the LQFP-64 over its leads, against 49 mm² today (lead span unconfirmed).
6. Unpowered inputs tolerate 3.6 V only. Okapi's terminals all pass through translators.

Hardware, Margay:
1. The FT231X is part of Margay's USB power path. Its 3.3 V output feeds the core rail on USB power, and removing it means a new 3.3 V source from VBUS. This is the largest Margay-specific change.
2. Terminal pins 3 to 6 of J2 reach the processor directly, where the 3.6 V unpowered limit applies.
3. The 48-pad L4 has exactly three wake-up pins for three wake sources.

Firmware:
1. The library port for Okapi is estimated at 130 to 250 changed or added lines, against 6,223 in the five core libraries. The AVR-bound code sits in sleep, the SD power functions, the direct port writes in `Okapi_Library`, and a few interrupt lines in `NW_Logger`.
2. Every sensor library compiles into the logger sketch, which makes all of them part of the port. Sensor firmware is untouched.
3. Several lines would compile and then behave differently: the sign of the Libelle accelerometer reading, a counter input that loses its pull-up, the `EXTERNAL` macro, and the last digit of some printed readings (`double` is 8 bytes on ARM).
4. `Okapi_Library`'s hardware layer would be rewritten with no host harness and no simulator behind it.
5. `Serial` cannot be both the USB port and the telemetry backhaul, as it is on Okapi now.

Tooling and workflow:

| Item | Change | Size |
|---|---|---|
| NW-Sim | None for Okapi (it has only ever modeled Margay). No emulator found runs an L4 logger beside a simulated AVR sensor | Large only if Margay moves |
| NW-Provision | A second back end beside `avrdude.py` (97 lines) | Medium |
| Identity storage | A new home for Page 0: Okapi's unused FRAM at 0x50, a small EEPROM, or a flash page | A decision first |
| NW-Device-Specification | Text that assumes EEPROM, avrdude, or one MCU for both loggers (`LIBRARY-DESIGN.md` line 341) | Small, after a decision |
| NW-Tests `compile.py` | A board per logger, and the board recorded with each result | Small |
| Board package | An STM32 board definition | Medium |
| Upload | STM32CubeProgrammer, installed by hand, for every upload route | Each user |
| SetTime_GUI | It resets the logger through a serial control line that native USB does not have | Small to medium |
| User documentation | Bootloader, upload, and provisioning sections branch by logger | Small to medium each |

## Integration with Margay

With Okapi on an STM32 and Margay on the AVR, the sensors, their libraries, the Schema 1 contract, the status-file format, and the form of a sketch stay shared. `NW_Core` and `NW_Logger` compile for two cores and are checked on both. A user who owns both loggers follows two upload procedures.

Moving Margay later puts more at stake: the simulator's whole logger suite is built on Margay, 28 deployment sketches include `Margay.h`, and the registry holds 226 Margay rows. Margay's size, pinout, and 50 built boards argue for leaving it until an STM32 Okapi has proven the path.

## Future-proofing

1. Longevity. ST's 10-year table (2025 capture) lists every active L4, U5, and U3 part to 2035.
2. Supply. This is the weakest point. On 2026-11-25 Digi-Key showed 0 of the L452RET6 at a 52-week lead time ($8.79), and 2,178 of the L476RGT6 ($13.12). No second maker was found. The ATMEGA1284P-MUR was itself shown as not normally stocked, with a 28-week lead time; this needs a check of its own.
3. Arduino core. STM32duino is active (six releases in 24 months), and one ST employee makes every release. Arduino's own Zephyr-based core is a second path for the U5.
4. Alternatives. The Renesas RA4M1 (5 V, an Arduino-maintained core, longevity to 2041) is worth one day on a bench; its standby current is unverified. The nRF52840, RP2040, ESP32, AVR128DB, and MSPM0 each fail one stated requirement.
5. Emissions. An L4 clocked at 80 MHz or less is tested in the same FCC frequency bracket as the 1284P.

## Pluses

1. Five or six hardware UARTs: console, telemetry, and each sensor bus on its own port.
2. Native USB, which removes the FT231X (Project-Okapi #76).
3. 160 kB of RAM or more against 16 kB, and hardware floating point. A 4,096-sample record of floats fills the 1284P's RAM.
4. A blank board takes firmware over USB with no programmer, and SWD gives a debugger.
5. Spare pins on Okapi, where the 1284P has none (verified in the netlist: all 32 in use).
6. One footprint across two ST generations.
7. Inputs that tolerate 5 V while powered.

## Minuses

1. Supply: lead times of a year and a single maker.
2. Sleep current rises from 0.15 µA to 1 to 2 µA at the chip.
3. A second architecture: two compile targets, two upload procedures, and no simulator for the STM32 logger.
4. A vendor programmer on every user's computer.
5. Native USB brings the license question (`positions.md`), an interaction with sleep, and a changed clock-setting procedure.
6. The identity block needs a new home and a new provisioning path.
7. On Okapi the change lands on top of the v0.8 work (#62, #76, #79, #80). On Margay it means a redrawn USB power path.

## Open decisions

1. The USB license route (`positions.md`).
2. Where Page 0 lives on an STM32 logger.
3. Whether a logger may restart from reset on every wake, which would open Standby at 0.125 µA.
4. Whether `NW_Logger` serves two cores through compile-time seams or splits by board.

## Recommendation (Claude, 2026-11-25; superseded by the decision at the top)

The decision keeps this recommendation's first sentence. It replaces the Okapi-first sequence below, and in "Integration with Margay" above, with one change of every logger together.

Stay on the ATmega1284P for Okapi v0.8.0 and for Margay. The serial-port pressure is met by the bridge chip of #80, and the FT231X has a replacement path in #76. Treat an STM32L452 Okapi as the next generation, to begin when a need arrives that no added part meets: on-board processing of waveforms, RAM for a telemetry backlog, or a bridge-chip replacement that proves as large as a new core.

Two inexpensive steps would replace estimates with measurements:
1. A trial compile of the libraries for an L4 target. The firmware report lists 14 questions that only a compile answers.
2. A Nucleo board with a DS3231, an SD card, and one ATtiny sensor: the Stop 2 current, the wake latency, and the sensor's I2C timing against a faster controller.

## Found along the way (AVR, today)

`DS3231_Logger::setAlarm()` takes an `unsigned int`, 16 bits on the 1284P, and `NW_Logger` passes it `_logInterval`, an `unsigned long` (verified: `DS3231_Logger.h` line 73, `NW_Logger.h` line 552). A logging interval above 65,535 s would be cut short. Whether the schedule code caps the interval first is unchecked.
