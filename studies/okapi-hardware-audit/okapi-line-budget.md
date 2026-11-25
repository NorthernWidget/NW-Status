# Okapi: the line budget

Every I/O line on Okapi's processor (IC1, ATmega1284P) and its expander (U41, MCP23018), with what waits for a line. The two tables are printed by a script from a netlist of `Project-Okapi/Hardware/KiCAD-10import/Okapi.kicad_sch` at 8e5b954, exported 2026-11-25. The "Placement" column is a proposal (Claude, 2026-11-25).

## The rule (Andy, 2026-11-25)

"Using the expander for things that are not mission critical, as in not needing very fast signal delivery, and keeping the direct lines to the MCU for the things that do."

Agreed with it, the same day:
1. Add a second expander (Project-Okapi #26 proposes one).
2. A signal that is fast, or that must wake the processor by itself, stays on a processor pin. Slow status and control lines go to an expander.
3. A control that keeps the board alive stays on a processor pin, because every expander line depends on the I2C bus.
4. Keep the budget in one place. This file is that place.

## Processor pins: 32 of 32 in use

| Pin | Net | Placement |
|---|---|---|
| PA0 | `CS_EXT` | processor pin: fast bus |
| PA1 | `GPIO_1` | processor pin: sensor terminal |
| PA2 | `GPIO_3` | processor pin: sensor terminal |
| PA3 | `LOG_INT` | processor pin: wakes the processor |
| PA4 | `GLOBAL_INT` | processor pin: wakes the processor |
| PA5 | `PARTICLE_GPIO` | processor pin: module line, wake-capable |
| PA6 | `PARTICLE_CTS` | processor pin: module line, wake-capable |
| PA7 | `PARTICLE_RTS` | processor pin: module line, wake-capable |
| PB0 | `~{LED_EN}` | could move to an expander |
| PB1 | `SD_CD` | could move to an expander |
| PB2 | `RTC_INT` | processor pin: wakes the processor |
| PB3 | `GPIO_2` | processor pin: sensor terminal |
| PB4 | `SD_CS` | processor pin: fast bus |
| PB5 | `MOSI` | processor pin: fast bus |
| PB6 | `MISO` | processor pin: fast bus |
| PB7 | `SCK` | processor pin: fast bus |
| PC0 | `SCL` | processor pin: I2C |
| PC1 | `SDA` | processor pin: I2C |
| PC2 | `C0` | processor pin: keeps the board powered |
| PC3 | `C1` | processor pin: keeps the board powered |
| PC4 | `ALIVE_LED` | could move to an expander |
| PC5 | `SDA_CTRL` | processor pin: selects the bus the expander is on |
| PC6 | `EN_BUS_SEC` | could move to an expander |
| PC7 | `EN_BUS_PRIME` | could move to an expander |
| PD0 | `RX` | processor pin: UART0 |
| PD1 | `TX` | processor pin: UART0 |
| PD2 | `RX_EXT` | processor pin: UART1 |
| PD3 | `TX_EXT` | processor pin: UART1 |
| PD4 | `GPIO_0` | processor pin: sensor terminal |
| PD5 | `LED1` | processor pin: PWM |
| PD6 | `LED2` | processor pin: PWM |
| PD7 | `LED3` | processor pin: PWM |

Pins that carry slow signals and could move: 5 (`~{LED_EN}`, `SD_CD`, `ALIVE_LED`, `EN_BUS_SEC`, `EN_BUS_PRIME`).

## Expander lines: 15 of 16 in use

| Line | Net |
|---|---|
| GPA0 | `Net-(U41-GPA0)` |
| GPA1 | `BMS_CTR` |
| GPA2 | free |
| GPA3 | `MPPT_CHRG` |
| GPA4 | `MPPT_FAULT` |
| GPA5 | `FAULT_PRIME` |
| GPA6 | `BUS_LOGIC_EN_PRIME` |
| GPA7 | `ADC_EXT_ALERT` |
| GPB0 | `BUS_LOGIC_EN_SEC` |
| GPB1 | `PG_LDO` |
| GPB2 | `3V3_AUX_PG` |
| GPB3 | `LBI` |
| GPB4 | `CSA_~{ALERT}` |
| GPB5 | `V_HP_SYNC` |
| GPB6 | `FAULT_SEC` |
| GPB7 | `PARTICLE_EN` |

## Waiting for a line

| Need | Issue | Kind |
|---|---|---|
| Logger watchdog DONE | Project-Okapi #35 (claims GPA2) | slow output |
| Module powered (PARTICLE_PG) | Project-Okapi #63 (claims GPA2) | slow input |
| Logger resets the module | Project-Okapi #26 | slow output |
| Logger ends a telemetry session (WD_DONE) | Project-Okapi #82 | slow output |
| Bridge chip interrupt | Project-Okapi #80 (can be polled) | optional input |

Four needs and one optional one wait for the single free line. All five are slow, which by the rule places them on an expander.

Project-Okapi #81 (2026-11-25) proposes a second MCP23018 for them, with GPA2 left to #35. Where it fits on the board is in `okapi-telemetry-room-study.md`.
