STATUS: COMPLETE

# Tooling, tests, provisioning, documentation, and Margay integration: what an STM32 Okapi would change

Agent report, 2026-11-25. Read-only study. Findings are appended as they are confirmed.

Conventions: paths are relative to `/home/awickert/Dropbox/NorthernWidget/github/` unless absolute. "UNVERIFIED" marks anything not checked against a file, a command, or a URL in this session. Sized estimates (small, medium, large) are my assessment and are labeled with their basis; they are not measurements.

## 1. NW-Sim

### 1.1 Facts: what exists (NW-Sim at commit 1fb1c0e)

- NW-Sim models one logger board, the Margay, in two versions. `src/boards/margay.c:64-67` lists `margay-3.0` and `margay-3.1`. `grep -rni okapi` over the repository returns two prose mentions (`README.md:4`, `src/parts/ds3231.h:2`) and no board model. There is no simulated Okapi today.
- The default core is `atmega1284p` at 8 MHz (`src/nw_sim.c:135-136`). The second core defaults to `attiny1634` (`src/nw_sim.c:143`).
- simavr is a build dependency at `../simavr` (upstream d6aed53 per `NW-Sim/CLAUDE.md`), carrying two local patches: `patches/simavr-tiny1634-usi.patch` (342 lines) and `patches/simavr-atmega1284p-sleep.patch` (187 lines).

### 1.2 Facts: how the board models attach to simavr

Every part attaches through simavr's C API directly. There is no abstraction layer between a part and simavr. Distinct simavr symbols used in `src/` (command: `grep -ohE` for `avr_*`, `AVR_*`, `TWI_COND_*`, etc. over `src/`, counted):

| simavr API | Uses in `src/` | What NW-Sim uses it for |
|---|---|---|
| `avr_t` | 87 | The core handle passed to every part |
| `avr_irq_t` | 41 | simavr's signal object; every pin and bus is one |
| `avr_raise_irq` | 40 | A part drives a pin or answers a bus byte |
| `avr_cycle_count_t` | 31 | Simulated time, in CPU cycles |
| `avr_io_getirq` | 28 | Look up a pin, the TWI, the SPI, the UART, or the ADC |
| `avr_irq_register_notify` | 24 | A part listens to a pin or a bus |
| `avr_twi_irq_msg` | 23 | Build an I2C message (start, address, data, ack, stop) |
| `AVR_IOCTL_IOPORT_GETIRQ` | 16 | GPIO pins: bus switch, rails, LEDs, card detect, alarm |
| `TWI_COND_*` (5 kinds) | 55 | The message-level I2C protocol of simavr's `avr_twi` |
| `avr_ioctl` | 12 | External pin drive, EEPROM load, UART flags, port state |
| `avr_cycle_timer_register[_usec]` | 7 | Timed events: conversions, the TPL5010 period, the clock's second |
| `AVR_IOCTL_IOPORT_SET_EXTERNAL` | 5 | Hold a line against the firmware's pullup (open-drain parts) |
| `AVR_IOCTL_EEPROM_SET` | 2 | Load Page 0 and Page 1 into the core's EEPROM (`src/nw_sim.c:94-95`) |
| `AVR_IOCTL_SPI_GETIRQ`, `SPI_IRQ_*` | 3 | The SD card on SPI (`src/boards/margay.c:396`) |
| `AVR_IOCTL_ADC_GETIRQ`, `ADC_IRQ_ADC0` | 4 | Battery divider and reference (`src/boards/margay.c:316-318`) |
| `AVR_IOCTL_UART_*` | 4 | Serial output capture (`src/nw_sim.c:112-130`) |
| `avr_core_watch_write`, `avr_register_io_write`, `avr_register_vector`, `avr_raise_interrupt`, `avr_regbit_set` | 8 | The ATtiny1634 TWI-slave and USI models, which emulate peripheral registers simavr lacks |

How each model attaches:

| Model | File | Attachment |
|---|---|---|
| Clock (DS3231M) | `src/parts/ds3231.c` | TWI message IRQ via `i2c_regs`; alarm pin as an `avr_irq_t`; cycle timer for the second (`src/boards/margay.c:275,300`) |
| SD card | `src/parts/sd_card.c` | `AVR_IOCTL_SPI_GETIRQ(0)` byte stream plus the chip-select port IRQ (`margay.c:396-397`) |
| On-board sensors (BME280, MCP3421) | `src/parts/bme280.c`, `mcp3421.c` | `AVR_IOCTL_TWI_GETIRQ(0)` (`margay.c:306,314`) |
| Rails and bus switch | `src/boards/margay.c:145-154,360-362` | `avr_irq_register_notify` on port C pins 6 and 5 |
| Watchdog (TPL5010) | `src/parts/tpl5010.c` | DONE pin by `avr_connect_irq`, reset line through `src/mcu_reset.c`, which works around `avr_reset()` (`NW-Sim/CLAUDE.md`, working rules) |
| Sensor as a simulated part | `src/parts/nw_sensor.c` | `i2c_regs` on the TWI IRQ |
| Sensor as a second core | `src/parts/sensor_mcu.c` | A second `avr_t` (`avr_make_mcu_by_name`, line 31); the controller's TWI messages are carried into the sensor's USI (`usi_i2c.c`) or TWI-slave (`tiny_twi.c`) step by step; `sensor_mcu.c:18-19` reads the **controller's** `TWCR` at address 0xBC (an ATmega1284P register) to learn how a read ends |
| Sensor's own chips | `src/boards/apis_sensor.c`, `walrus_sensor.c`, `src/parts/pin_i2c.c` | A bit-level I2C bus on the sensor core's port pins |

### 1.3 Facts: simavr-specific lines against emulator-neutral lines

Measured by regular expression over the tracked sources (a line counts as simavr-specific when it names a simavr type, function, macro, header, or dereferences `avr->`). This counts lines that touch the API. It does not count lines whose logic depends on simavr's message-level TWI model without naming it, so it is a lower bound on coupling.

| Group | Total lines | Lines naming a simavr symbol | Share |
|---|---|---|---|
| `src/*.c`, `src/*.h` (entry point, reset) | 453 | 69 | 15 % |
| `src/boards/*` | 738 | 52 | 7 % |
| `src/parts/*` | 3929 | 408 | 10 % |
| `tests/*/check.c` (three conformance checkers) | 1009 | 167 | 17 % |
| `tools/wave.c` | 78 | 12 | 15 % |
| All C sources | 6207 | 708 | 11 % |

Six of 40 files under `src/` include no simavr header (`board_margay.h`, `sensor_board.c`, `walrus_sensor.c`, `bme280.h`, `ds3231.h`, `nw_sensor.h`); the other 34 do. The chip models with the least simavr contact are the ones built on `i2c_regs`: `bme280.c` 4 of 184 lines, `ds3231.c` 11 of 220, `sd_card.c` 11 of 330, `nw_sensor.c` 7 of 139. The files with the most are the ones that emulate or bridge MCU peripherals: `sensor_mcu.c` 45 of 177, `usi_i2c.c` 32 of 230, `pin_i2c.c` 29 of 232, `tpl5010.c` 27 of 179, `mcu_reset.c` 21 of 65.

### 1.4 Facts: tests and transcripts, and what each protects

Expected counts are from `.claude/skills/nw-verify/SKILL.md` (measured there 2026-11-10 at NW-Sim 1fb1c0e). I did not run them in this session.

| Entry point | Cases or checks | What it protects |
|---|---|---|
| `tests/run.sh` (per board, `--board margay-3.0` or `margay-3.1`) | 9 cases plus one both-ways comparison; skill reports "19 OK" | Recorded serial transcript, LED timeline, and card contents of real Margay firmware: `margay_basic`, `walrus_margay`, `margay_scan`, `margay_programmed`, `margay_discovered`, `margay_missing`, `margay_overrun`, `margay_nocard`, `margay_blank` (`tests/run.sh:84-92`). Programmed against discovered are diffed against each other (`tests/run.sh:185-192`) |
| `tests/in_the_loop.sh` | 2 (walrus, apis) per board | A sensor's own ATtiny1634 firmware answering the logger's library across a simulated bus, with the sensor's own chips modeled |
| `tests/usi_conformance/run.sh` | 12 checks | The simulator's ATtiny1634 USI against the datasheet |
| `tests/sleep_conformance/run.sh` | 32 checks | The simulator's ATmega1284P sleep modes and external reset against its datasheet |
| `tests/chip_conformance/run.sh` | 63 checks | MS5803, MCP9808, DS3231M, TPL5010 models against their datasheets |

Baselines: 2 boards x (9 logger cases with `.txt`, `.leds`, `.commits` + 2 in-the-loop cases with `.txt`, `.commits`) = 62 files under `tests/baseline/`. Every logger case builds a **Margay** sketch (`Margay_Library/examples/*` or `NW-Tests/sketches/*_Margay`). No case builds an Okapi sketch.

### 1.5 Facts: emulators that could run an STM32L4 or U5 logger (web, checked 2026-11-25)

**QEMU.**

| Item | Finding | Source |
|---|---|---|
| STM32 machines | `stm32vldiscovery` (STM32F100), `netduino2` (STM32F205), `netduinoplus2` (STM32F405), `olimex-stm32-h405` (STM32F405), `b-l475e-iot01a` (STM32L475VG) | https://www.qemu.org/docs/master/system/arm/stm32.html |
| STM32U5 | Not listed. The page says "There are many other STM32 series that are currently not supported by QEMU" | same |
| STM32L4x5 SoC, implemented | EXTI, SYSCFG, RCC, GPIOA to GPIOH, USART1-3, UART4-5, LPUART1 | https://raw.githubusercontent.com/qemu/qemu/master/hw/arm/stm32l4x5_soc.c (read through a summarizing fetch) |
| STM32L4x5 SoC, `create_unimplemented_device` | I2C1, I2C2, I2C3, SPI1, SPI2, SPI3, RTC, PWR, FLASH (controller), ADC, IWDG, WWDG, LPTIM1, LPTIM2, TIM1-8 and TIM15-17, OTG_FS, SDMMC1, DMA1, DMA2 | same |
| QEMU AVR target | "limited to USART & 16-bit timer devices"; no ATmega1284P and no ATtiny device named | https://www.qemu.org/docs/master/system/target-avr.html |

A logger needs I2C (sensors, clock), SPI (card), the RTC or an EXTI wake, and a low-power mode. On QEMU's only L4 machine, the first three are unimplemented stubs and PWR is a stub.

**Renode.**

| Item | Finding | Source |
|---|---|---|
| STM32 platform files in `platforms/cpus` on master | stm32f0, f042, f072, f103, f4, f412, f429, f746, f777, g0, h7, h743, h747, h753, l071, l072, l151, l552, w108, wba52 (20 files). No `stm32l4*` and no `stm32u5*` | `https://api.github.com/repos/renode/renode/contents/platforms/cpus` (124 entries listed) |
| STM32 peripheral models in renode-infrastructure | 65 files with STM32 in the name, including `STM32F7_I2C.cs`, `STM32F1_I2C.cs`, `STM32SPI.cs`, `STM32L_RTC.cs`, `STM32F4_RTC.cs`, `STM32_GPIOPort.cs`, `STM32_PWR.cs`, `STM32L0_PWR.cs`, `STM32L0_LpTimer.cs`, `STM32_IndependentWatchdog.cs`, `STM32_FlashController.cs`, `STM32L0_FlashController.cs`, `STM32L5_RCC.cs`, `STM32L0_RCC.cs`, `STM32_USB.cs`, `STM32_ADC.cs`, `STM32L5_ADC.cs` | `https://api.github.com/repos/renode/renode-infrastructure/git/trees/master?recursive=1` (2320 entries, not truncated) |
| Chip models relevant to a logger | `SDCard.cs` and `BME280.cs` exist. No file named for DS3231, MS5803, MCP9808, LIS3DH, MCP23xxx, or ADS1xxx | same tree |
| CPU architectures | Arm, Arm-M, Arm64, RiscV, PowerPC, Sparc, X86, Xtensa. No AVR | `https://api.github.com/repos/renode/renode-infrastructure/contents/src/Emulator/Cores` |
| Co-simulation | The documented mechanism links a Verilator HDL model against Renode's integration library; the page names AXI-Lite and UART and no I2C | https://renode.readthedocs.io/en/latest/tutorials/co-simulating-custom-hdl.html |
| External control | Files `ExternalControlBusPeripheral.cs`, `ExternalControlSPIPeripheral.cs`, `CANExternalControlBus.cs` exist; I did not read them or their documentation. Whether they can carry an I2C peripheral: UNVERIFIED | same tree |

Whether Renode's existing I2C, RTC, RCC, PWR, and flash models are register-compatible with a specific L4 or U5 part: UNVERIFIED. A third-party result reports one Renode L0 Nucleo board as not working under NuttX (https://nuttx.apache.org/docs/latest/guides/renode.html, seen in search results only, not read).

**Others.** Wokwi: its STM32 documentation URL (`https://docs.wokwi.com/guides/stm32`) returned HTTP 404; its STM32 coverage is UNVERIFIED and I found no other source. I did not check SimulIDE, Proteus, or Keil's simulator.

**Co-simulation with a simavr-run ATtiny over I2C.** Neither QEMU nor Renode contains an AVR core that models an ATtiny1634 with its USI (QEMU: ATmega with USART and a 16-bit timer only; Renode: no AVR core). The sensor side would stay on simavr. NW-Sim's sensor bridge consumes simavr's message-level TWI events and runs the sensor core inside each bus step (`sensor_mcu.c:91-120`), and it reads the controller's `TWCR` (`sensor_mcu.c:18-19`). No published bridge between Renode or QEMU and simavr turned up in the pages I read; I did not run a dedicated search for one. UNVERIFIED that none exists.

### 1.6 Assessment: what would have to be written, sized

Size terms used in this report are mine and are a proposal: **small** is confined to one repository, under about 200 changed lines, with no new external tool; **medium** is 200 to 1500 lines, or one new external tool, or a new documentation surface; **large** is a new emulator integration, more than 1500 lines, or work that needs hardware in hand. The basis for NW-Sim is its own history: 124 commits on 15 distinct commit days between 2026-09-24 and 2026-11-10 (`git log`) produced 6207 lines of C, two simavr patches, and three conformance suites; of those, 15 commits touched the second-core bridge and its USI patch, and 3 touched the 1284P sleep patch and its conformance suite.

| Option | What would be written | Size | Basis |
|---|---|---|---|
| A. Renode logger, simavr sensor | (1) A platform file for the chosen L4 or U5 part. (2) Any peripheral model Renode lacks or models differently for that part, with conformance checks against the reference manual (the analog of `tests/sleep_conformance`, 377 lines here). (3) The board parts: reuse Renode's `SDCard` and `BME280`, and port or wrap the rest of `src/parts` (DS3231M, TPL5010, MCP3421 and Okapi's own chips, which NW-Sim does not model today). (4) A bridge from Renode's I2C bus to the simavr sensor core with shared simulated time. (5) New test drivers and baselines | Large | New emulator, new language (Renode peripherals are C# or Python; NW-Sim parts are C), and item 4 has no existing example that I found |
| B. QEMU logger | Items 1 to 5 above, plus I2C, SPI, RTC, PWR, and flash-controller models that QEMU's L4 SoC stubs out, and for a U5 a whole SoC | Large, and larger than A | QEMU source list above |
| C. An emulator-neutral layer inside NW-Sim | Replace the 708 lines that name simavr symbols with an interface (pin, bus message, timer, reset), keep simavr as one back end. This does not by itself supply an STM32 core; it is the precondition for A or B to reuse the C parts | Medium | 708 of 6207 lines; all five test entry points must stay byte-identical |
| D. Host-compiled logger against NW-Sim parts | Compile `Okapi_Library`, `NW_Logger`, and the sketch natively against an Arduino shim whose `Wire`, `SPI`, and pin calls drive the part models and the simavr sensor core. The 11 library harnesses already compile library code on the host against stub `Arduino.h` and `Wire.h`. This would exercise the Schema 1 handshake, file writing, and scheduling logic. It would not exercise the STM32 core, its `Wire`, its clocks, sleep, interrupts, or flash | Medium | Harness precedent; `nw_sim.c` is 312 lines and the bridge 177; depends on option C or a second attachment path |
| E. No simulation of the STM32 logger | Nothing | None | |

What option E forfeits. Today no test simulates an Okapi (section 1.1), so no existing coverage of Okapi is lost. What is lost is the path the present design leaves open: because the two loggers share an MCU, an Okapi board file beside `margay.c` (426 lines) plus models of Okapi's own chips would bring Okapi firmware under the same transcript tests. On an STM32 that path closes. Sleep and wake behavior, which `tests/sleep_conformance` (32 checks) and the Margay transcripts check for the 1284P, would be checked for an STM32 Okapi only on the bench. A change in `NW_Core` or `NW_Logger` would still be exercised by the Margay cases, but only on the AVR build of that shared code.

## 2. NW-Provision, NW-Registry, and the specification

### 2.1 Facts: NW-Provision, file by file (commit 65af7ad)

| File | Lines | AVR-specific content | Architecture-neutral content |
|---|---|---|---|
| `src/nw_provision/avrdude.py` | 97 | All of the hardware access: `avrdude -c <programmer> -p <part> -U eeprom:r/w:<file>:r` (lines 30-56). Reads the whole EEPROM, patches, writes the whole EEPROM back | `patch_eeprom`, `patch_page1`, `page0_of`, `page1_of` (lines 59-97) are byte slicing on "the top 64 bytes of an image"; they assume the store is a flat array whose length is known |
| `src/nw_provision/devices.py` | 29 | The `Device` record has `eeprom_size` and `avrdude_part` fields (lines 8-10). Okapi is `("Okapi", "ATmega1284P", 4096, "m1284p", 0xFF, 0x4F, page1="blank")` (line 23) | `name`, `i2c_address`, `board_type_high`, `page1` |
| `src/nw_provision/cli.py` | 335 | `--programmer`, `--port`, `--part` options are documented as avrdude arguments (lines 48-50, 192-194). The write path is read-EEPROM, patch, write, read back (lines 146-177). The size check `len(eeprom) != dev.eeprom_size` (lines 150, 206). The "EEPROM: ... Page 0 at offset" echo (line 122) | Argument parsing, registry handling, `--dry-run`, `verify`, `list`, printing |
| `src/nw_provision/page0.py` | 113 | Two comments name EEPROM (lines 4, 103) | The whole Page 0 builder and verifier. No code depends on the MCU |
| `src/nw_provision/page1.py` | 265 | One comment names EEPROM (line 4) | The Page 1 builders |
| `src/nw_provision/registry.py` | 118 | None found (`grep -niE 'avr|eeprom|atmega|attiny'` returns nothing) | All |
| `tests/test_avrdude.py` | 163 (16 tests) | 52 lines name avrdude, EEPROM, or a part | The patch and slice tests |
| `tests/test_cli.py` | 405 (25 tests) | 39 lines name avrdude, EEPROM, or a part; the CLI tests mock `read_eeprom` and `write_eeprom` (UNVERIFIED in detail: counted by grep, not read line by line) | |
| `tests/test_page0.py`, `test_page1.py`, `test_registry.py` | 172, 247, 162 (30, 41, 19 tests) | 0 lines | All |
| `README.md` | 214 | Line 3 ("via avrdude"), line 13 ("Requires ... `avrdude` on your PATH"), lines 46-48 (options), lines 88-117 (re-flash order, `-D`, EESAVE, fuses), lines 121-128 (device table with avrdude part), line 152 (physical location in EEPROM) | Page layouts, registry use |
| `CLAUDE.md` | 19 | "The stored half is the top 64 bytes of EEPROM ... Margay 0x0FC0, ATtiny1634 0x00C0, ATtiny841 0x01C0" | |

Re-flash behavior today, from `NW-Provision/README.md:90`: "Margay and Okapi are safe either way. Their upload goes through the serial bootloader, whose avrdude recipe carries `-D` (`NorthernWidget:avr` `platform.txt` line 18): no chip erase, EEPROM untouched." A logger's identity therefore survives every sketch upload today with no user action.

### 2.2 Facts: NW-Registry

- CSV files only (`groups.csv`, `board_types.csv`, `units/*.csv` including `units/okapi.csv`). Columns: `board_type, group_id, individual_id, firmware_id, hw_version, location, notes` (`NW-Registry/CLAUDE.md`).
- No MCU, EEPROM size, or programmer is recorded per unit. The word EEPROM appears in prose only (`README.md:5,54,60,83`; `CLAUDE.md:31,35,37`).
- The serial number is `board_type` (2 bytes), `group_id` (2 bytes), `individual_id` (2 bytes), `firmware_id` (2 bytes, always 0x0000). There is no field that would hold a 96-bit silicon unique ID.

### 2.3 Facts: every statement in NW-Device-Specification that assumes EEPROM, avrdude, FW_COMMIT, or an AVR (commit be1e466)

Term counts by `grep -cE`: README.md EEPROM 38, avrdude 3, FW_COMMIT 1, ATmega 3, ATtiny 12, fuse 2. RELEASING.md EEPROM 3, FW_COMMIT 1, ATtiny 1, fuse 1. LIBRARY-DESIGN.md EEPROM 6, AVR 3, ATmega 2, ATtiny 12, PROGMEM 1, `F(` 2, core names (`arduino:avr`, `NorthernWidget:avr`, `ATTinyCore`) 7.

Statements that bind a **logger** (and therefore an STM32 Okapi):

| File:line | Statement | Kind |
|---|---|---|
| README.md:111-112 | Pages 0 and 1 are "Persistent (EEPROM or equivalent)" | Already neutral: "or equivalent" |
| README.md:117 | "The stored half is a single 64-byte image, byte for byte the top 64 bytes of the device's EEPROM in the same order" | Assumes EEPROM with a top |
| README.md:123-137 | Section "Physical EEPROM layout": `#define STORED_BASE (EEPROM.length() - 64)`, `EEPROM.read(STORED_BASE + i)` | Assumes the Arduino `EEPROM` object and a meaningful `length()` |
| README.md:140 | "The top of EEPROM protects identity and calibration from any code that writes EEPROM sequentially from address 0" | Rationale tied to a byte-addressed EEPROM |
| README.md:146-151 | Provisioning table: Okapi, ATmega1284P, 4096 B, 0x0FC0, `m1284p`; "NW-Provision uses the avrdude part, which also serves as a hardware safety check: avrdude verifies the chip's signature bytes" | Names avrdude and an AVR part for Okapi |
| README.md:208, 211 | `0xFF` is "Unprogrammed EEPROM"; "0xFF is the hardware default of blank EEPROM" | Holds for erased flash as well (erased STM32L4 flash reads 0xFF; UNVERIFIED for every U5 mode) |
| README.md:253-256 | Build commit at 0x18-0x1B, build flags at 0x1C | Neutral as a layout |
| README.md:285 | "serves Page 0 from SRAM, not from EEPROM ... EEPROM keeps zeros in those six bytes ... The build wrapper (NW-Build) defines `FW_COMMIT` from git at compile time ... an Arduino IDE build leaves it blank" | Assumes EEPROM; the `FW_COMMIT` define is a compiler flag and is not AVR-bound in itself |
| README.md:291 | Page 1: "32 bytes, persistent (EEPROM-backed)" | Assumes EEPROM |
| README.md:783 | Okapi appendix: "Schema 1 formalizes its EEPROM serial number as Page 0" | Names EEPROM for Okapi |
| README.md:791 | Okapi Block 3: "Build commit=0x00000000 ... (a logger's build is its library's, reported in the status file)" | Neutral |
| README.md:842, 853 | Margay "carries Page 0 in EEPROM, keeps Page 1 there"; Schema 0 "8 bytes at the very end of EEPROM" | Margay only |
| README.md:1021 | Release gate: "Page 0 EEPROM provisioned via nw-provision" | Names EEPROM |
| README.md:20 | History: Schema 0 is "in the last 8 bytes of the ATmega1284p's EEPROM" | History; Margay only |
| RELEASING.md:58 | "Page 0 (0x00-0x1F, EEPROM-backed identity) ... build commit ... (served copy only, from `FW_COMMIT`)" | Names EEPROM |
| RELEASING.md:111-113 | "Page 0 served from the top of EEPROM"; "the ATTinyCore 'EEPROM retained' fuse keeps it across reflashes"; "Compile for the target with `arduino-cli`" | Lines 111-112 are in the sensor-firmware checklist; `arduino-cli` is neutral |
| LIBRARY-DESIGN.md:26, 64 | "Page 0 identity from EEPROM (top 32 bytes ...)" | Device side |
| LIBRARY-DESIGN.md:337 | Acceptance per step: compile `Apis_Demo` for `arduino:avr:uno` and `NorthernWidget:avr:NW1284p` "with flash/RAM recorded against the baseline" | Names two AVR FQBNs as the acceptance targets |
| LIBRARY-DESIGN.md:341 | "The two loggers run the same MCU (ATmega1284P: Margay.cpp line 369, Okapi.cpp line 250)", the premise on which `NW_Logger` was extracted | A stated premise that an STM32 Okapi would falsify |
| LIBRARY-DESIGN.md:497, 524, 584-586, 653, 725-727 | Flash and SRAM measurements, all "Measured on `NorthernWidget:avr:NW1284p`", including `Walrus_Okapi` 63706 to 60368 bytes | Recorded AVR numbers; they would not describe an STM32 build |
| LIBRARY-DESIGN.md:511 | "the `String` a Margay actually builds against (`NorthernWidget:avr:NW1284p`, MightyCore's `WString.{h,cpp}`)" | AVR core internals |
| LIBRARY-DESIGN.md:606 | "A plain literal on an AVR is copied into RAM at startup", hence `F()`, `snprintf_P`, `PSTR` | AVR memory model (Harvard). On a Cortex-M a `const` literal stays in flash; STM32duino accepts `F()` and `PSTR` as compatibility macros (UNVERIFIED in this session beyond general knowledge) |
| LIBRARY-DESIGN.md:803-818 | The header-only argument, measured on `arduino:avr:uno`: `Wire`'s static instance and "three 32-byte buffers" | AVR `Wire` internals; the STM32duino `Wire` buffer design differs (see section 6) |

Statements that bind **sensors only** (unchanged by a logger move): README.md:61, 73, 266, 521, 621, 640 (the 16-byte USI buffer of ATTinyCore), 717-719, 952; LIBRARY-DESIGN.md:62, 136-140, 246-254, 273, 279, 311, 432.

### 2.4 Facts: what an STM32 back end would meet

**Where Page 0 and Page 1 could live.**

| Store | Facts found | Source |
|---|---|---|
| Emulated EEPROM in flash (STM32duino `EEPROM` library) | On a part without data EEPROM the library uses "the last page of the flash" (`stm32_eeprom.c:110`). `E2END` is `FLASH_PAGE_SIZE - 1` (`stm32_eeprom.h:119`) and `EEPROM.length()` returns `E2END + 1` (`EEPROM.h:396-401`), so the specification's `EEPROM.length() - 64` still evaluates. A byte write goes "to the EEPROM buffer, then the whole buffer is written into flash" (`stm32_eeprom.h:142-143`); a buffered API (`eeprom_buffer_fill`, `eeprom_buffer_flush`) exists | stm32duino/Arduino_Core_STM32 `main`, `libraries/EEPROM/src` |
| A reserved flash page written by a host tool | Same physical store as above, written from outside. Needs the page address for the chosen part (flash size and page size). STM32U5 erase granularity is 8 KB; U5 endurance is 10 kcycles, 100 kcycles on up to 256 KB per bank (search summary of ST training material and an RM0456 mirror). STM32L4 page size and endurance: UNVERIFIED in this session | https://st.com/resource/en/product_training/stm32u5-memory-flash.pdf (search result, not opened) |
| OTP bytes | STM32L4: "1 KB of user OTP memory (128 double words)" (ST community post citing the reference manual; address UNVERIFIED). STM32U5: 512 bytes at 0x0BFA0000 to 0x0BFA01FF (RM0456 mirror). OTP is write-once. The specification makes the I2C address at 0x1F writable and persisted (`README.md:266`), and Margay's Page 1 calibration is rewritten by provisioning (`NW-Provision/src/nw_provision/avrdude.py:76-87`) | https://community.st.com/stm32-mcus-security-36/stm32l476-otp-area-security-policy-question-163046 ; https://stm32.dirba.io/rm0456-stm32u5/07-embedded-flash-memory-flash/ |
| External I2C memory | The Okapi already carries an MB85RC512T FRAM at 0x50 on its on-board bus (`NW-Device-Specification/README.md:974`; `Project-Okapi/README.md:161`). `grep -ni 'fram\|MB85'` over `Okapi_Library/src` returns nothing: the library does not use it today. A host PC has no I2C path to it; writing it needs the logger's firmware or a bench adapter | workspace files |

**Whether re-flashing erases the identity.**

- STM32duino's upload script passes `--erase all` to STM32CubeProgrammer only when called with `-e`; the default command line is `--connect ... --download <file> <address> --start` (`stm32CubeProg.sh:15, 217-218, 307-340`). The board menu's DFU and serial methods do not add `-e` (`boards.txt:14509, 14514`).
- Whether STM32CubeProgrammer's `--download` erases only the pages an image covers: UNVERIFIED (not confirmed against ST documentation in this session).
- dfu-util: "the host erases pages before they are written"; a `mass-erase` modifier exists and must be combined with `force` (https://dfu-util.sourceforge.net/dfuse.html).
- A sketch that grows into the last flash page would overwrite an identity stored there. Nothing in the STM32duino files I read reserves that page from the linker for L4 or U5; UNVERIFIED either way.
- Today's equivalent guarantee is one flag: `-D` in the NorthernWidget upload recipe (`platform.txt:18`).

**Tools.**

| Tool | Facts found | Source |
|---|---|---|
| STM32CubeProgrammer CLI (`STM32_Programmer_CLI`) | The tool STM32duino calls for SWD, J-Link, serial, and DFU uploads on L4 and U5. Not bundled: the script aborts with "STM32CubeProgrammer not found ... Please install it or add '<STM32CubeProgrammer path>/bin' to your PATH" | `stm32CubeProg.sh:64-69`; `boards.txt:14497-14515, 15171-15186` |
| OpenOCD | STM32duino offers "OpenOCD STLink (SWD)" and "OpenOCD DapLink (SWD)" for L4 and U5 | `boards.txt:14521-14527, 15195-15199`; `platform.txt:253-258` |
| Black Magic Probe | Offered for L4 and U5 | `boards.txt:14517-14519, 15191` |
| dfu-util | Programs STM32 ROM DfuSe devices by address (`-a 0 -s <address>:leave -D file`) | https://dfu-util.sourceforge.net/dfuse.html |
| st-flash (stlink-org) | The project's device list includes STM32L4 and STM32U5 (search summary; page not opened) | https://www.github.com/stlink-org/stlink/blob/testing/doc/supported_devices.md |
| pyOCD | UNVERIFIED: no source found in this session | |

**The 96-bit unique ID.** STM32L4 has a 96-bit unique device ID at base address 0x1FFF7590 that the user cannot alter (RM0351 mirror, https://stm32.dirba.io/rm0351-stm32l47-48-49-4a/49-device-electronic-signature/). STM32U5 has a 96-bit unique device identifier (RM0456 mirror); its address is UNVERIFIED. The specification's serial number is Block 2 of Page 0, 8 bytes: board type (2), group ID (2), unique ID (2), FirmwareID (2, written 0x0000) (`README.md:236-242`), assigned by the manufacturer and recorded in NW-Registry. The silicon ID is 12 bytes and is assigned by ST. It does not fit in Block 2, and the specification defines no field for it.

### 2.5 Assessment: NW-Provision and the specification

- NW-Provision splits cleanly at one file. `page0.py`, `page1.py`, and `registry.py` (496 lines, 90 tests) carry no architecture. `avrdude.py` (97 lines) and the avrdude-shaped options in `cli.py` are the back end. A second back end means a second module with the same four operations (read store, patch, write store, read back), a `Device` record that names a back end instead of an avrdude part, and a second set of mocked tests. Size: medium, because the storage decision and a new external tool come with it.
- The storage choice sets the rest. Emulated EEPROM in the last flash page keeps the specification's formula and the library's `EEPROM.read()` calls; it makes identity survival depend on what each upload path erases, where today it depends on one flag. OTP cannot hold the writable address byte or a re-provisioned calibration. The on-board FRAM keeps identity out of the MCU's flash altogether and survives any erase, at the cost of a provisioning path through the firmware or a bench adapter and a second transport in `NW_Pages`.
- The provisioning route changes with the connector. Today one 6-pin ISP header serves the bootloader and the EEPROM. On an STM32 the analog is SWD (a different header and a different programmer) or the ROM bootloader over USB or UART. The avrdude signature check that the specification cites as a safety feature (`README.md:146`) has no direct replacement unless the tool reads the device ID itself.
- The specification needs a decision before text: whether "top 64 bytes of EEPROM" remains the rule with "EEPROM" read as the core's emulation, or the rule becomes "a 64-byte stored image, location per device". The table at `README.md:148-156` would gain a column or lose its avrdude one. The lines to touch are listed in section 2.3; The logger-binding table there has 14 README rows, 2 RELEASING.md rows, and 7 LIBRARY-DESIGN.md rows.
- The 96-bit ID is an addition, not a replacement: it can serve as a cross-check recorded in NW-Registry (a new column), or be ignored. Using it as the serial number would break the Block 2 format that 226 Margay rows and 15 Okapi rows in the registry follow (`grep -c .` on `units/margay.csv` and `units/okapi.csv`, each minus a header line; header presence UNVERIFIED).

## 3. NW-Tests, NW-Build, the board package, the bootloader, nw-verify, and the hooks

### 3.1 Facts: NW-Tests (commit 39d87c7)

| File | What it does | AVR-bound content |
|---|---|---|
| `compile.py` (89 lines) | Compiles every directory under `sketches/` with one FQBN and writes `results.md` and `results.json` | One FQBN for the whole run: `FQBN = os.environ.get("FQBN", "NorthernWidget:avr:NW1284p")` (line 23). The matrix is sensor by logger (`<Sensor>_<Logger>`, lines 63-64) with one board for both loggers. Flash and RAM are parsed from "Sketch uses (\d+) bytes" and "Global variables use (\d+) bytes" (lines 43-44), which are arduino-cli messages (whether STM32duino's size recipe yields both lines: UNVERIFIED) |
| `harness.py` (32 lines) | Runs every `*/extras/test/run.sh`: host compiler, stub `Arduino.h` and `Wire.h`, recorded baseline | None. 11 harnesses exist (`ls */extras/test/run.sh`: Apis_Library, DS3231_Logger, Haar_Library, Libelle_Library, MCP23018, MS5803, NW_Core, NW_Logger, NW_Thermistor, T9602_Library, Walrus_Library). They already run library code on a 64-bit host, which is not an AVR |
| `style_check.py` (201 lines) | Checks added lines against the file's own style | None (`grep -niE 'avr|fqbn|1284'` returns nothing) |
| `version_check.py`, `names_check.py`, `make_sketches.py` | Version and name consistency; sketch generation | None found by the same grep |
| `kicad/*` | Schematic and board checks | None; they act on KiCad files |
| `sketches/` | 22 sketches: 13 `*_Margay`, 9 `*_Okapi` (`ls NW-Tests/sketches`). The skill's "16 of 18" predates four of them; current pass count UNVERIFIED (not run) | The `*_Okapi` sketches compile against `Okapi_Library`, which carries the AVR code listed in section 6 |
| `.github/workflows/tests.yml` | CI | `arduino-cli core install arduino:avr NorthernWidget:avr` and the NorthernWidget package index URL |
| `results.md` (2026-11-11) | Recorded sizes; 20 of 22 cells pass, the two MaxBotix cells fail | Header: "Board `NorthernWidget:avr:NW1284p`". Okapi cells, for example Walrus 64666 / 3192 |

Note: `NW-Tests/CLAUDE.md` says "expect 8 of 8" harnesses and the nw-verify skill says "7 of 7"; 11 `run.sh` files exist today. I did not run `harness.py`. The current count is UNVERIFIED.

### 3.2 Facts: NW-Build (commit bb8fc04; private plan repository with working code)

NW-Build holds a plan (README.md 314 lines, NOTES.md 281 lines) and an implementation (`src/nw_build/`, 1024 lines; tests 575 lines; README line 98 reports "52 tests, no hardware").

| File | Lines | Lines naming avrdude, EEPROM, fuse, EESAVE, `:avr:`, ATtiny, 1284, programmer, bootloader, or `.hex` |
|---|---|---|
| `build.py` | 226 | 3 |
| `cli.py` | 212 | 42 |
| `devices.py` | 44 | 7 |
| `fuses.py` | 150 | 67 |
| `gitinfo.py` | 59 | 0 |
| `libraries.py` | 91 | 0 |
| `sensors.py` | 113 | 0 |
| `upload.py` | 128 | 38 |

- The device table gives both loggers one row: `_LOGGER = dict(fqbn="NorthernWidget:avr:NW1284p", family="logger", upload="serial", upload_protocol="arduino", upload_speed=57600, avrdude_part="m1284p")`, and `"Okapi": Device("Okapi", **_LOGGER)` (`devices.py:26-33`).
- Upload has two routes, "serial" (`--port`) and "isp" (`--programmer`) (`upload.py:39-47`). The artifact is assumed to be `<sketch>.ino.hex` (`upload.py:51-52`, `build.py:181-182`).
- The commit stamp is passed as `--build-property compiler.cpp.extra_flags=...` and `compiler.c.extra_flags=...` (`build.py:57-59`). The stamp itself comes from `git rev-parse` (`gitinfo.py`) and is not AVR-bound.
- `fuses.py` is the EESAVE guard for ISP uploads to ATtiny sensors (README lines 54-66). It applies to sensors, not to a logger.
- README line 246: "Arduino_Boards needs no change for uploads."
- README lines 194-195 give the loggers' Page 0 offset as 0x0FE0; the specification gives the stored image offset as 0x0FC0 (README.md:150-151). The two figures describe different things only if 0x0FE0 predates the 2026-09-23 renumbering; I did not resolve this. UNVERIFIED which is current in NW-Build's intent.

### 3.3 Facts: the board package (Arduino_Boards at 96e6d42; mod-Arduino_Boards at 1f1b1d6)

- `mod-Arduino_Boards` HEAD is an ancestor of `Arduino_Boards` HEAD (`git merge-base --is-ancestor` succeeds; 120 against 127 commits) and has four modified tracked files (the tarball and three optiboot build outputs). It is an older working copy of the same repository (same `origin`).
- The package is one platform, `NorthernWidget:avr`, version 0.3.1, distributed as `NorthernWidgetAVR.tar.bz2` through `package_NorthernWidget_index.json` on the repository's `master` branch. The index has one entry in `platforms`, with `"architecture":"avr"` and `"toolsDependencies":[]`.
- The board is 21 lines of `boards.txt` (`NW1284p.*`): `upload.tool=avrdude`, `upload.protocol=arduino`, `upload.speed=57600`, fuses 0xF7, 0xDE, 0xFD, `bootloader.file=NW/NW1284p.hex`, `build.mcu=atmega1284p`, `build.f_cpu=8000000L`, `build.core=arduino:arduino`, `build.variant=NW1284p`.
- `platform.txt` defines only avrdude recipes. The upload recipe carries `-D` (line 18).
- The variant is one file, `variants/NW1284p/pins_arduino.h` (344 lines). The package also ships a copy of MightyCore under `cores/` and ten bundled libraries (Wire, EEPROM, SPI, SD, SoftwareSerial, and others).
- Packaging is manual: `autotar.sh` is one `tar` command, and the index holds a hand-written size and MD5.
- `Arduino_Boards/README.md` line 56: "At the time of writing, we support only AVR boards."

### 3.4 Facts: optiboot and the bootloader workflow

- The bootloader is optiboot, built by `Arduino_Boards/bootloaderCompilation/optiboot/make1284p.sh`: `make UART=0 LED=C4 AVR_FREQ=8000000L BAUD_RATE=57600 LED_START_FLASHES=3 BIGBOOT=0 atmega1284p`, copied to `NorthernWidgetAVR/bootloaders/NW/NW1284p.hex`.
- `optiboot/` in the workspace is a clone of upstream `Optiboot/optiboot` with local modifications to build outputs (`git status --short`).
- A user installs it with an ISP programmer on the 6-pin header through "Tools > Burn Bootloader" (`Project-Okapi/README.md:199-222`, `Project-Margay/README.md:272-293`, `NorthernWidget.github.io/_pages/tutorial.md:185-215`).
- NW-Build README line 246 and 274: the core lists no programmers, so the tool burns the logger bootloader "with avrdude directly"; that chip erase wipes the EEPROM.

### 3.5 Facts: the nw-verify skill and the hooks

- `.claude/skills/nw-verify/SKILL.md` names `compile.py` ("expect 16 of 18"), `harness.py`, `version_check.py`, and the five NW-Sim entry points with `SIMAVR=<checkout>`. The counts assume one FQBN and one simulator.
- The hooks live in `~/.claude/hooks/`, not in the workspace `.claude/` (which holds only `skills/`). `block-release.sh` matches git and `gh` commands. `nw-style-check.sh` runs `style_check.py` on staged `.ino/.cpp/.h/.hpp/.c` files. Neither names an architecture.

### 3.6 Facts: how an STM32 board is defined and distributed in the Arduino system

- STM32duino (`STMicroelectronics:stm32`) latest release is 3.1.0, published 2026-11-12; `main` reads `version=3.2.0-dev` (GitHub API; `platform.txt:8`). Its Boards Manager URL is `https://github.com/stm32duino/BoardManagerFiles/raw/main/package_stmicroelectronics_index.json` (core `README.md:42`).
- The core ships generic entries for 86 STM32L4 part numbers and 16 STM32U5 part numbers (`grep -o 'GenL4.menu.pnum.GENERIC_L4...='` and the U5 equivalent over `boards.txt`). A generic board's FQBN is menu-driven; for example `GenL4` with `pnum=GENERIC_L476RGTX`, an `upload_method`, and a `usb` option (`boards.txt:13607-13618, 14189-14194, 17823-17826`).
- Generic variant files are generated: "All generic variants are now automatically generated in the variant folder"; "Only the linker script is not automatically generated", and `generic_clock.c` holds the clock setup. A board is declared by copying `board_entry.txt` lines into `boards.txt`. The wiki's section on a specific (non-generic) board is marked under construction. Contributions go by pull request (https://github.com/stm32duino/Arduino_Core_STM32/wiki/Add-a-new-variant-(board)).
- The Arduino platform specification allows a package to reference another vendor's core: "The platform.txt settings are inherited from the referenced core platform", "The bundled libraries from the referenced platform are used", "The programmers from the referenced platform are made available". Its stated goal is to reduce a new hardware definition "to just the boards.txt file". `boards.local.txt` "can be used to override properties defined in boards.txt" and "must be placed in the same folder as the boards.txt it supplements" (https://arduino.github.io/arduino-cli/1.6/platform-specification/). The page does not say whether a local file survives a platform update.
- The NorthernWidget package already uses a core reference: `NW1284p.build.core=arduino:arduino` (`Arduino_Boards/NorthernWidgetAVR/boards.txt`). Its index has one platform entry with `"architecture":"avr"`.
- Build flags: STM32duino defines `compiler.cpp.extra_flags=` and `compiler.c.extra_flags=` empty and places them in the compile recipes (`platform.txt:98, 101, 172, 175`). NW-Build injects its commit defines through those two properties (`NW-Build/src/nw_build/build.py:57-59`).
- Artifacts: STM32duino's upload recipe sends `{build.project_name}.bin` (`platform.txt:220`); a `.hex` is also produced (`platform.txt:190`).
- AVR compatibility in the core: STM32duino `main` takes ArduinoCore-API as a submodule (`cores/arduino/api`), whose `deprecated-avr-comp/avr/` directory holds `pgmspace.h`, `interrupt.h`, and `dtostrf.h`; `pgmspace.h` defines `PROGMEM` empty, `PSTR(str)` as `(str)`, `pgm_read_byte` as a dereference, and `snprintf_P` as `snprintf`. No `avr/sleep.h`, `avr/wdt.h`, or `avr/power.h` is in that directory. Whether release 3.1.0 has the same layout as `main`: UNVERIFIED.
- `Wire`: `BUFFER_LENGTH` is 32, described as a minimal length that "is increased when needed" (`Wire.h:39-45`). `requestFrom` takes `(uint8_t address, size_t len)` (`Wire.h:293`).
- Bundled libraries on `main`: EEPROM, IWatchdog, SPI, Servo, SoftwareSerial, Wire, Keyboard, Mouse, USBDevice, and others (directory listing). No low-power or RTC library is in that list; they are separate STM32duino repositories (UNVERIFIED: not opened).

**Three ways to define a NorthernWidget STM32 board.**

| Route | What it is | What the user installs | Who controls releases |
|---|---|---|---|
| A variant upstream in STM32duino | A pull request adding the board (or relying on the generic entry for the part) | The STM32duino package only | STM32duino's maintainers and release schedule |
| `boards.local.txt` | A file dropped beside STM32duino's `boards.txt` in the user's Arduino data directory | The STM32duino package, then a hand-copied file | The user; survival across a package update is not stated by the specification |
| An own platform in the NorthernWidget index | A second `platforms` entry with `"architecture":"stm32"`, whose `boards.txt` references the STM32duino core | Both packages: STM32duino for the core and tools, NorthernWidget for the board | Northern Widget, as for the AVR package today |

Whether a referencing platform inherits STM32duino's variant search path and its `tools.stm32CubeProg` recipe without copying them: UNVERIFIED. The specification says tool references do "not result in any other resources being inherited", and I did not test a build.

**What a user installs to upload over USB DFU.** (1) The Arduino IDE. (2) The STM32duino package through its Boards Manager URL. (3) STM32CubeProgrammer from st.com, on the PATH, because the upload script requires it (`stm32CubeProg.sh:64-69`). (4) A way into the ROM bootloader, which on STM32 parts is selected by the BOOT0 pin or an option bit at reset; the details for a given L4 or U5 are in ST's AN2606, which I did not open (UNVERIFIED). (5) On Linux, device permissions for the DFU device, and on Windows, a USB driver for it: both UNVERIFIED in this session. STM32duino's `dfuMethod` passes a USB vendor and product ID (`boards.txt:14514`; the script's help text gives `0x0483` and `0xdf11` as examples).

### 3.7 Assessment: per tool

| Tool | AVR-bound today | What a second architecture adds | Parameterize or duplicate |
|---|---|---|---|
| `NW-Tests/compile.py` | One `FQBN` for every sketch | An FQBN per logger (the `_Okapi` sketches to an STM32 FQBN with menu options); the STM32 core and toolchain in CI; a per-result `fqbn` in `results.json` | Parameterize: a logger-to-FQBN table. Small |
| `NW-Tests/harness.py` and the 11 harnesses | Nothing | Nothing required. `Okapi_Library` has no harness today (it is absent from `ls */extras/test/run.sh`) | No change |
| `NW-Tests/style_check.py`, `version_check.py`, `names_check.py`, `kicad/*` | Nothing | Nothing | No change |
| `NW-Tests` CI workflow | `core install arduino:avr NorthernWidget:avr` | A second index URL and core install; a larger toolchain download per run (size UNVERIFIED) | Parameterize. Small |
| NW-Build | `devices.py` gives both loggers one row; `upload.py` has two routes and a `.hex` artifact; `fuses.py` is AVR | A third upload route (DFU, SWD, or ROM serial), a `.bin` artifact, FQBN options, and the provisioning call for the new store. The commit-define mechanism carries over unchanged (same two properties exist in STM32duino) | Parameterize `devices.py` and `upload.py`; `fuses.py` stays sensor-only. Medium |
| Board package (`Arduino_Boards`) | One AVR platform, optiboot hex, MightyCore copy | One of the three routes in 3.6; the README's install walkthrough doubles | Duplicate (a second platform or an upstream variant). Medium |
| optiboot workflow | `make1284p.sh`, ISP burn, fuses | Nothing to build if the ST ROM bootloader is used; the "Burn Bootloader" step disappears for Okapi and remains for Margay. A custom USB bootloader would be a new artifact to maintain | Not parameterizable; one path per architecture |
| `nw-verify` skill | Expected counts for one FQBN and for simavr | New expected counts for the Okapi sketches on the STM32 build; a line for any STM32 simulation if one exists | Edit the skill. Small |
| Hooks (`block-release.sh`, `nw-style-check.sh`) | Nothing | Nothing | No change |
| `mod-Arduino_Boards` | An older working copy of Arduino_Boards | Nothing | No change |

## 4. NW-Status (commit 397c2e0)

- `nw_status.py` (551 lines) generates the table. Two columns are per logger: "Compiles: Margay" and "Compiles: Okapi" (`LIB_COLS`, line 76). Both read `NW-Tests/results.json` by the key `<Sensor>_<Logger>` (`compile_result`, lines 184-192). The file carries one `fqbn` for all results (`compile.py:75`); `nw_status.py` does not read or print it.
- No column records an MCU, an architecture, a core, or a flash or RAM size (`grep -niE 'avr|fqbn|1284|attiny|mcu|architecture' nw_status.py` matches only the compile lines above).
- Hardware columns "Schema 1: firmware" and "Page 0 provisioned + tested" are manual cells from `nw_status_manual.csv`; their current values for the sensors say "Page 0 from EEPROM" and "compiled for ATtiny1634" in prose (lines 15-18 of that file).
- The Okapi and Margay rows share every column definition. Nothing in the table would show that the two loggers were built for different cores.

### 4.1 Assessment

The table is architecture-blind by construction, which is a fact about it and not a defect while both loggers share a board. With Okapi on another core, "Compiles: Okapi" would report results from a different FQBN than "Compiles: Margay" with no visible sign. Two additions would make the difference visible, each one fact per column: an "MCU" or "Core" column on the device rows, and the FQBN carried per result. Size: small (`nw_status.py` reads one more key; `compile.py` writes it). The manual cells that say "EEPROM" would need rewording only for Okapi.

## 5. Documentation and user workflow

### 5.1 Facts: pages a user follows today

| Page | Lines | Content tied to the ATmega1284P, ISP, the serial bootloader, or EEPROM |
|---|---|---|
| `Project-Okapi/README.md` (689 lines) | 20-23 | "ATMega1284p ... 8 MHz" in the specifications |
| | 82-83 | "Custom bootloader and board definition for ATMega1284p available via ... Arduino_Boards" |
| | 171-174 | "FTDI USB-Serial converter" on the UART |
| | 199-222 | "Installing the bootloader": 6-pin ICSP header, four AVR programmers, board "ATMega1284p 8MHz", "Tools --> Burn bootloader", Linux permissions note, ISP driver note |
| | 382-395 | The 66-minute timer text refers to "the ATmega" once |
| `Project-Margay/README.md` (626 lines) | 272-293 | "Installing the bootloader", same procedure |
| | 295-340 | `MargaySetup` sketch at 38400 baud; "SN Set" and "SN Read" write and read the serial number "in EEPROM" |
| | 342-367 | Custom software: MightyCore settings for the ATmega1284p |
| `Margay_Library/README.md` (91 lines) | 59-61 | Identity and calibration are "the top 64 bytes of its EEPROM, written by NW-Provision" |
| | 75-76 | Cyan error: reset the clock with SetTime_GUI |
| `Okapi_Library/README.md` (35 lines) | (2 matching lines) | Short; no upload procedure |
| `Arduino_Boards/README.md` (93 lines) | 10-80 | The whole install procedure for the AVR package; line 56 "we support only AVR boards" |
| `NorthernWidget.github.io/_pages/tutorial.md` (809 lines) | 89-106 | Board definitions for Northern Widget (AVR) and ATTinyCore |
| | 129-142 | Materials: USB cable, ISP programmer list |
| | 185-237 | Bootloading by ISP; uploading by USB or ISP |
| | 300-445 | "Okapi: full breakdown", a sketch walkthrough |
| | 504-518 | Troubleshooting: board "likely should be 'ATMega1284p 8MHz'"; setting the clock |
| | 559-616 | Telemetry: the Okapi sketch for a Particle Boron |
| `SetTime_GUI/README.md` (61 lines) | 18-55 | Plug in by USB, run the GUI. The program opens the first serial port at 38400 baud (`NW_Logger_TimeSet.pde:143`) and resets the logger by toggling DTR (`.pde:217-219`). The logger accepts a time stamp during boot (`NW_Logger/src/NW_Logger.cpp:83-108`, `serialTimeSet`) |
| `NW-Provision/README.md` (214 lines) | 3, 13, 46-48, 88-128, 152 | See section 2.1 |

### 5.2 Facts: the user's steps today for a logger

1. Install the Arduino IDE.
2. Add one Boards Manager URL and install "Northern Widget Data Logger AVR Boards" (one package serves Margay and Okapi).
3. Once per board, with an ISP programmer on the 6-pin header: "Burn Bootloader".
4. Provision Page 0 and Page 1 with `nw-provision write ... --programmer <id>` over the same ISP header (or `MargaySetup` "SN Set" for the Schema 0 serial).
5. Upload a sketch over USB through the FTDI serial bootloader (protocol `arduino`, 57600 bps). EEPROM is untouched (`-D`).
6. Set the clock over the same USB serial port with SetTime_GUI (DTR reset, 38400 baud).

### 5.3 Assessment: what would need rewriting for an STM32 Okapi, and what the steps would become

| Page | Rewrite |
|---|---|
| `Project-Okapi/README.md` | The MCU lines (20-23, 82-83), the UART line if the USB-serial converter changes (171-174), and the whole "Installing the bootloader" section (199-222), which becomes either "no bootloader to install" or a different procedure. The sketch walkthrough (228-370) stands if the library API is unchanged |
| `Arduino_Boards/README.md` | A second install section, with new screenshots, or a pointer to STM32duino's own instructions; line 56 ("we support only AVR boards") |
| `NorthernWidget.github.io/_pages/tutorial.md` | Board definitions (89-106), materials (129-142), bootloading (185-215), uploading (219-237), and troubleshooting (504-511) each assume one procedure for every logger; each would branch by logger. The tutorial presents Margay and Okapi side by side (245-445) |
| `SetTime_GUI/README.md` and the program | Unchanged if Okapi keeps a USB-serial converter with DTR wired to reset. With native USB CDC the DTR toggle (`.pde:217-219`) would not reset the MCU and the boot-time window in `serialTimeSet()` (`NW_Logger.cpp:83-87`) would not be reached that way; the GUI or the firmware handshake would change, and the README with it |
| `NW-Provision/README.md` | A second back end's options, the re-flash-order section (88-117) with a statement of what survives an STM32 upload, and the device table (121-128) |
| `Okapi_Library/README.md`, `Okapi_Library/CLAUDE.md` | The MCU named in `CLAUDE.md` line 3 ("the Okapi ATmega1284p data logger"); the README is 35 lines and names no procedure |
| `Project-Margay/README.md`, `Margay_Library/README.md` | No change in step one |

The user's steps for an STM32 Okapi, under the USB DFU route (each step's facts are in 3.6; steps 3 to 5 depend on hardware choices outside this report):

1. Install the Arduino IDE (unchanged).
2. Add the STM32duino Boards Manager URL and install that package (and the NorthernWidget STM32 entry if the own-index route is taken). A user with both loggers keeps the NorthernWidget AVR package as well.
3. Install STM32CubeProgrammer and put it on the PATH.
4. No bootloader to burn: the DFU bootloader is in ROM. Put the board into it (BOOT0 or an equivalent; mechanism UNVERIFIED and board-dependent).
5. Upload with the DFU method selected in the Tools menu.
6. Provision Page 0 and Page 1 through whichever store and tool are chosen (section 2.4).
7. Set the clock with SetTime_GUI, changed or unchanged per the row above.

## 6. Integration with Margay

### 6.1 Facts: what the two loggers share today, and where the AVR is in it

AVR-construct counts are from the pattern scan described in the sources log (commented-out lines included).

| Component | `src/` lines | Lines with an AVR construct | What they are |
|---|---|---|---|
| NW_Core | 1583 | 3 | `#include <EEPROM.h>` and `EEPROM.read(base + i)` in `NW_Pages.h:9, 31, 33`. `library.properties`: `architectures=*` |
| NW_Logger | 2309 | 54 | `<avr/pgmspace.h>`, `<avr/sleep.h>`, `<avr/wdt.h>`, `<avr/power.h>`, `<EEPROM.h>` (`NW_Logger.h:16-20`); `cbi` on `_SFR_BYTE` (h:56); `keep_SPCR`, `keep_ADCSRA` (h:566-567); `ISR(PCINT0_vect)` (cpp:22); the Schema 0 serial read from EEPROM (cpp:42-54); `PCMSK`, `PCIFR`, `PCICR` (cpp:136-138); `SPCR` (cpp:301); `cli()` and `sei()` (cpp:1096-1109); 20 `PROGMEM` strings and a `pgm_read_byte` (`NW_Message.h:82-137`). `library.properties`: `architectures=avr` |
| Okapi_Library | 1026 | 33 | Direct port access `DDRC`, `PORTC`, `PINC` for the rail select (`Okapi.cpp:528-561`); `set_sleep_mode(SLEEP_MODE_PWR_DOWN)`, `sleep_bod_disable()`, `sleep_cpu()`, `ADCSRA` (654-670); `SPCR`, `power_spi_disable()`, `power_spi_enable()` (713-746). No host harness |
| Margay_Library | 924 | 22 | The same sleep and SPI pattern (`Margay.cpp:577-616`), `ADCSRA` (191, 357) |
| DS3231_Logger | 381 | 7 | `snprintf_P` and `PSTR` (cpp:115-146); the `<avr/pgmspace.h>` include is already inside `#ifdef __AVR__` (h:20-21) |
| Sensor libraries (Walrus, Apis, Haar, Libelle, Liasis, T9602, Tally, MaxBotix), MS5803, MCP3421, MCP23018, NW_BME280, NW_Thermistor | 130 to 1393 each | 0 | |
| SdFat, Adafruit ADS1X15, Adafruit BME280 | third-party | not scanned | STM32 support UNVERIFIED in this session |

Further facts:

- `NW_Logger` exists because "The two loggers run the same MCU (ATmega1284P: Margay.cpp line 369, Okapi.cpp line 250)" (`LIBRARY-DESIGN.md:341`), and its rule is "a function moves here only when Margay and Okapi have the same body" (`NW_Logger/CLAUDE.md`).
- Sleep is already a per-board hook: `sleepNow()` is implemented in each board library (`LIBRARY-DESIGN.md:364`; `Okapi.cpp:654`, `Margay.cpp:577`).
- The status LED relies on AVR timer behavior: the comment at `NW_Logger.cpp:416-417` explains `analogWrite()` in terms of `OCR1A` on the 16-bit Timer1.
- `NW_WIRE_CHUNK` is 32, "the AVR Wire buffer" (`NW_Device.h:32`). STM32duino's `BUFFER_LENGTH` is also 32 as a minimum (section 3.6).
- A sketch written for one logger differs from the same sketch for the other in three lines of 24: the comment, the include, and the constructor (`diff NW-Tests/sketches/Walrus_Margay/Walrus_Margay.ino NW-Tests/sketches/Walrus_Okapi/Walrus_Okapi.ino`).
- `Deployments/` holds 93 `.ino` files: 28 include `Margay.h`, none includes `Okapi.h`, and 3 use raw AVR constructs (`DDRB`, `PORTB`, `DDRC`, `avr/` includes, `sleep_`, `wdt_`, `ISR(`).
- The status and data file formats name no architecture (`grep -ciE 'avr|eeprom|atmega|1284' DATA-FORMAT.md` gives 0).
- NW-Registry has 15 Okapi rows and 226 Margay rows (line counts minus one assumed header line each).

### 6.2 Assessment: Okapi on STM32, Margay on AVR

**What stays shared without change.** The specification's register contract and file formats; every sensor library; `NW_Core`'s device, report, and readings classes; `NW-Provision`'s page builders and the registry; the sketch form (`watch()`, `discover()`, the run loop); the host harnesses; style and version checks.

**What forks.**

- `NW_Logger` becomes a two-architecture library. Its portable bulk (card layout, files, schedule, messages, status rows) stays one body; the interrupt attachment, the Schema 0 EEPROM read, the SPI power save, the critical sections, and the LED PWM assumption need an AVR form and an STM32 form behind `#if` or behind new board hooks. Its extraction rule ("same body on both") no longer decides what belongs in it. The four `avr/` includes at the top of `NW_Logger.h` stop every STM32 compile until they are guarded, since three of them have no counterpart in the STM32 core.
- `NW_Core/NW_Pages.h` either keeps `EEPROM.read()` (it compiles against STM32duino's emulation) or gains a storage back end, depending on the choice in section 2.4.
- `Okapi_Library` is rewritten where it touches registers: port access, sleep, SPI power. That is 33 of 1026 lines by count, and it is the part with no simulator and no harness behind it.
- Size and RAM records split. Every flash and SRAM figure in `LIBRARY-DESIGN.md` and `NW-Tests/results.md` is an AVR figure; the `F()` and `PROGMEM` work recorded there saves RAM on a Harvard-architecture AVR and is neutral on a Cortex-M.
- Byte-identical `.hex` as the acceptance test for a refactor (workspace `CLAUDE.md`) would need to hold on two toolchains for any change to shared code.

**How a user who owns both would experience it.** Two board packages in one IDE and two entries in the Tools menu; two upload procedures (serial bootloader with no extra software against DFU with STM32CubeProgrammer, or whichever route is chosen); two first-time setups (ISP "Burn Bootloader" for Margay, none or a different one for Okapi); two provisioning commands with different programmers; possibly two clock-setting behaviors. The sketch itself and the sensor libraries would look the same. Error messages and failure modes at upload differ between avrdude and STM32CubeProgrammer.

**What a Margay deployment sketch needs to run on Okapi.** If it uses only the logger API: the include, the constructor, and the board selection, as today. If it touches registers or `avr/` headers directly (3 of 93 files in `Deployments/` do), those lines must be rewritten. Any reliance on a 16-bit `int` would surface on a 32-bit core; I did not audit the sketches for it. UNVERIFIED how many are affected.

### 6.3 Assessment: the second step, moving Margay later

Constraints as stated in the task and in the workspace memory index (not re-verified against the repositories in this session): a fixed 50.1 x 30.4 mm outline, a fixed terminal pinout, 50 boards built at v3, and a goal of being buildable in university labs and modest assembly houses.

What it would add:

- **The simulator's subject.** Every NW-Sim logger case runs Margay firmware on the simulated ATmega1284P: 9 cases and a both-ways comparison on each of two board versions, 2 in-the-loop cases on each, and the 32-check sleep conformance suite with its simavr patch (section 1.4). Moving Margay removes the MCU those tests are about. Options A to E of section 1.6 then apply to Margay, and option E forfeits coverage that exists today, which is not the case for Okapi.
- **Two Margay generations for the life of the built boards.** 226 registry rows and 28 deployment sketches are AVR Margays. `Margay_Library` would carry both architectures, or fork by hardware major version, for as long as v2 and v3 boards are in the field. `MODEL_2v0` to `MODEL_3v0` already select behavior at construction (`Margay.cpp:217`); an architecture is a compile-time difference and cannot be selected that way.
- **Provisioning with calibration.** Margay's Page 1 holds calibration that provisioning writes from the board model (`devices.py:22`, `page1="margay"`), where Okapi's is blank. The store chosen for Okapi is tested under rewrite for the first time on Margay.
- **`MargaySetup`.** The hardware test and Schema 0 serial sketch (`Project-Margay/README.md:295-340`) writes EEPROM and exercises AVR peripherals; it would need its own port or retirement.
- **The build-anywhere question.** Programming a blank board changes from an AVR ISP programmer and a bootloader hex to either no programmer at all (ROM bootloader over USB, if the board exposes it) or an SWD probe. Which is easier for a small lab depends on the hardware route and on access to STM32CubeProgrammer; I did not verify its license or download terms. UNVERIFIED.

What it would remove:

- The two-procedure split for a user with both loggers, for new boards only.
- The AVR half of `NW_Logger`'s architecture guards, once no AVR logger is supported; with built AVR Margays in the field that date is not near.
- The dependence on the NorthernWidget AVR platform, MightyCore copy, and optiboot build for new loggers. The sensors still need ATTinyCore and an ISP programmer, so the AVR toolchain and an ISP stay on a builder's bench either way.

What it would not change: the sensors, the specification's register contract, the sketches' form.

## 7. The sensors and their firmware

### 7.1 Facts

- The three Schema 1 firmware sketches I read include only AVR-side and sensor-side headers: Apis `SlowSoftI2CMaster.h`, `WireS.h`, `<avr/sleep.h>`, `<EEPROM.h>` (`Apis_LiDAR_Firmware.ino:1-4`); Walrus `<SlowSoftWire.h>`, `<MS5803.h>`, `<Wire.h>`, `<EEPROM.h>` (`Walrus_I2C_5BA.ino:14-17`); Haar `SlowSoftI2CMaster.h`, `<avr/sleep.h>`, `<avr/power.h>`, `WireS.h`, `<EEPROM.h>` (`Haar_Firmware.ino:3-7`).
- `grep -nE 'Margay|Okapi|1284|ATmega'` over those three files returns no line. The firmware refers to its bus partner only as "the controller".
- `FW_COMMIT` in firmware is a preprocessor string with a blank default (`Apis_LiDAR_Firmware.ino:49-50`, `Walrus_I2C_5BA.ino:62-63`, `Haar_Firmware.ino:43-44`), set by NW-Build for the sensor's own build. It does not depend on the logger.
- The sensor libraries that a logger compiles contain no AVR register, `avr/` include, `PROGMEM`, or `EEPROM` use: 0 matching lines in `src/` for Walrus_Library, Apis_Library, Haar_Library, Libelle_Library, Liasis_Library, T9602_Library, Tally_Library, MaxBotix_Library, MS5803, MCP3421, MCP23018, NW_BME280, and NW_Thermistor (pattern list in the sources log). Their `library.properties` declare `architectures=*` where checked (Walrus, Apis, MCP3421, MCP23018, NW_BME280).
- The Schema 1 contract as written is transport-level: "This specification is transport-agnostic. The 32-byte page layout is a data structure. The physical layer is separate." (`NW-Device-Specification/README.md:162`). The I2C transport text (README.md:166) specifies a register-addressed read of up to 32 bytes.
- The specification states no bus speed, no clock-stretching rule, no minimum bus-free time between transactions, and no logic level. `grep -niE 'clock stretch|stretch|bus free|100 kHz|400 kHz|pull-?up'` over the README returns no line. `NW_Logger/src/NW_Schedule.h:37` records "default 100 kHz (no setClock() anywhere in the logger path)".
- One controller-side constant is named after the AVR: `#define NW_WIRE_CHUNK 32 ///< the AVR Wire buffer` (`NW_Core/src/NW_Device.h:32`). The specification's 16-byte limit for a Walrus (README.md:640) is a property of the sensor's ATTinyCore USI buffer, not of the logger.
- Timing that the sensors have only ever met from an 8 MHz AVR controller: the gap between a STOP and the next START, and between the pointer write and the read (`NW_Device.cpp:76-81`), is whatever the ATmega1284P's `Wire` produces. The USI path on a Walrus is a software-assisted peripheral. Whether an ATtiny1634 USI or TWI peripheral keeps up with back-to-back transactions from a faster controller at 100 kHz is UNVERIFIED; no test in the workspace exercises it, and NW-Sim's bus is message-level (section 1.2), so it would not show it either.

### 7.2 Assessment

Nothing in the sensor firmware or in the Schema 1 register contract depends on the logger's architecture: the firmware never names its controller, the sensor-side libraries hold no AVR construct, and the specification declares itself transport-agnostic. Two things sit outside what the code can confirm. (1) Bus timing: the sensors have been exercised only by an 8 MHz AVR's `Wire`, the specification states no timing or level requirement, and no test covers a faster controller's inter-transaction gap against the ATtiny1634's USI. That is a bench question for the first STM32 board. (2) Logic levels and pull-ups, which are hardware and outside this report.

## 8. Consolidated change list

Sizes use the definition in section 1.6 and are assessments. "Recurring cost" is what continues after the one-time work.

| Repository or tool | What changes | One-time effort | Basis | Recurring cost | What breaks if not done |
|---|---|---|---|---|---|
| NW-Sim | Nothing for step one (no Okapi model exists). Optional: options A to D of 1.6 | None, or medium (C, D), or large (A, B) | 708 of 6207 lines name simavr; emulator survey in 1.5 | For A to D: a second simulator path to keep passing | Nothing that works today. Okapi firmware stays unsimulated, and the route to simulating it through the shared MCU closes |
| simavr patches | None | None | | | |
| NW-Provision | A second back end beside `avrdude.py`; `Device` names a back end; new mocked tests; README | Medium | 97-line back end, 335-line CLI, 16 + 25 back-end tests; a new external tool | Two back ends to keep in step with the specification | An STM32 Okapi cannot be given a Page 0; `begin()` paths that gate on it report `Page0Invalid` |
| NW-Registry | Optionally a column for the silicon ID | Small | CSV only | None | Nothing |
| NW-Device-Specification | The stored-image rule and its table (README 117-151), the Okapi appendix (783), 285 and 291, RELEASING 58, LIBRARY-DESIGN 337 and 341 | Small in lines; needs a decision first | Lines listed in 2.3 | Two storage descriptions to maintain | The specification contradicts the hardware for Okapi |
| NW_Core | `NW_Pages.h` storage access; the `NW_WIRE_CHUNK` comment | Small | 3 lines | Two compile targets | Compiles as is against the emulated EEPROM, if that store is chosen; otherwise Page 0 is unreadable |
| NW_Logger | Guard or replace 54 AVR lines; `architectures=`; new board hooks for interrupts and SPI power | Medium | 54 of 2309 lines; no simulator on the STM32 side | Every later change compiled and checked on two cores | No Okapi sketch compiles: three `avr/` headers do not exist in the STM32 core |
| Okapi_Library | Port access, sleep, SPI power rewritten for the STM32 core; pin map | Medium to large | 33 of 1026 lines by count; needs the board in hand; no harness | Low-power behavior verified on the bench only | No Okapi firmware |
| Margay_Library | None in step one | None | | | |
| Sensor libraries, MS5803, MCP3421, MCP23018, NW_BME280, NW_Thermistor | None found | None | 0 AVR constructs | A second compile target in the matrix | Nothing |
| DS3231_Logger | Confirm `snprintf_P` and `PSTR` compile (compat macros exist in ArduinoCore-API) | Small | 7 lines | | A compile error if the macros are missing in the released core (UNVERIFIED) |
| Third-party libraries (SdFat, Adafruit ADS1X15, Adafruit BME280) | Confirm STM32 support | Small | Not checked | | Compile failures |
| NW-Tests `compile.py` and CI | Logger-to-FQBN table; second core in CI; per-result FQBN | Small | 89-line script, one constant | Longer CI; two toolchains to keep installed | Okapi sketches are compiled for the wrong MCU and pass while saying nothing about the real target |
| NW-Tests harnesses, style, version, KiCad checks | None | None | | | |
| NW-Build | Third upload route, `.bin` artifact, FQBN options, Okapi row | Medium | `devices.py` 44, `upload.py` 128, `cli.py` 212 lines; 52 tests | Two upload families | `nw upload --device Okapi` targets a serial bootloader that is not there |
| Arduino_Boards | A NorthernWidget STM32 board by one of three routes (3.6); README | Medium | A new platform entry or an upstream pull request | A dependency on STM32duino's release cadence and menu structure | Users select a generic part by hand and set clock, pins, and upload options themselves |
| optiboot | None for Okapi | None | | The AVR bootloader remains for Margay | Nothing |
| nw-verify skill | New expected counts | Small | One file | | A moved count reads as a regression |
| Hooks | None | None | | | |
| NW-Status | A core or MCU column; FQBN per result | Small | `nw_status.py` reads results by name only | None | The Okapi and Margay compile columns silently describe different targets |
| Project-Okapi README | MCU, bootloader, and upload sections | Small to medium | Lines 20-23, 82-83, 171-174, 199-222 | | Users follow an ISP procedure that does not apply |
| NorthernWidget.github.io tutorial | Five sections branch by logger | Medium | Lines 89-106, 129-142, 185-237, 504-511 | Two procedures kept current | As above, on the public site |
| SetTime_GUI | Nothing if DTR reset is preserved; otherwise the reset handshake | None, or small to medium | `.pde:217-219`; `NW_Logger.cpp:83-108` | | The clock cannot be set by the documented method |
| Deployment sketches | None for Margay; Okapi has none in `Deployments/` | None | 0 of 93 include `Okapi.h` | | Nothing |
| Sensor firmware (Project-Apis, -Walrus, -Haar, and others) | None found | None | No logger reference in code | A bench check of bus timing with the new controller | Nothing known |

Moving Margay later would add to this table: NW-Sim (large, or loss of the 62-baseline suite and the sleep conformance checks), Margay_Library (medium to large, and two generations supported), `MargaySetup` (medium), Project-Margay README (small to medium), NW-Provision's Margay Page 1 path on the new store (small once the back end exists), and the 28 deployment sketches (per sketch, small).

## 9. Assessment: pluses and minuses for the surrounding infrastructure

These concern tooling, tests, provisioning, documentation, and integration only. The hardware and firmware merits of the MCU are outside this report.

Pluses:

- The sensor side and the Schema 1 contract are untouched: no sensor firmware, sensor library, or register rule names the logger's MCU.
- NW-Sim loses no existing coverage in step one, because it does not model an Okapi.
- NW-Provision is already split so that 496 of its 958 source lines, and 90 of its 131 tests, do not care about the back end.
- NW-Build's commit-stamping mechanism uses two build properties that STM32duino also defines.
- The ST ROM bootloader removes the "Burn Bootloader" step and its ISP programmer for the logger.
- STM32duino already ships generic L4 and U5 definitions, an EEPROM emulation with the Arduino `EEPROM` interface, and AVR compatibility macros for `PROGMEM` code.
- A sketch's form does not change; the logger API is the same.

Minuses:

- `NW_Logger`'s founding premise, one MCU for both loggers, stops holding, and shared logger code must be compiled, measured, and checked on two cores from then on.
- The STM32 logger has no simulator behind it: QEMU's L4 machine stubs I2C, SPI, RTC, and PWR; Renode has no L4 or U5 platform file; neither has an AVR core to pair with the simavr sensor. The route to an Okapi model inside NW-Sim, which the shared MCU keeps open today, closes.
- Identity survival across uploads, which is one avrdude flag today, becomes a property of the chosen store and of each upload tool's erase behavior, and has to be proven per route.
- A user needs an additional vendor tool (STM32CubeProgrammer) for the upload routes STM32duino provides for L4 and U5, and a user with both loggers follows two procedures.
- Every size and RAM figure on record, and the byte-identical-`.hex` acceptance habit, are AVR measurements; they would need a second set.
- Documentation that treats "a Northern Widget logger" as one procedure (the tutorial, the board package README) branches.
- Okapi's register-level code is rewritten with no harness and no simulator, on a board that must exist first.

## 10. UNVERIFIED items and what I could not check

UNVERIFIED (each is marked where it appears):

1. Whether STM32duino's size recipe produces both of the lines `compile.py` parses.
2. The current `harness.py` and `compile.py` pass counts (not run; the skill, `NW-Tests/CLAUDE.md`, and the file system give 7, 8, and 11 harnesses).
3. Whether NW-Build's 0x0FE0 Page 0 offset or the specification's 0x0FC0 stored-image offset is the intended current figure in NW-Build.
4. The detail of how `tests/test_cli.py` mocks the back end (counted by grep, not read).
5. Whether erased flash reads 0xFF on every relevant STM32U5 configuration.
6. STM32L4 flash page size, endurance, and OTP address; STM32U5 unique-ID address. The L4 unique-ID address, the U5 OTP range, and the U5 page size and endurance come from third-party mirrors or search summaries of ST documents, not from ST's own PDFs.
7. Whether STM32CubeProgrammer's `--download` erases only the pages an image covers; whether anything reserves the last flash page from the linker.
8. pyOCD support for L4 and U5; OpenOCD target files; the completeness of st-flash's U5 support.
9. How a given L4 or U5 enters its ROM bootloader (AN2606 not opened); Linux permissions and Windows drivers for DFU; STM32CubeProgrammer's license and download terms.
10. Whether STM32duino release 3.1.0 has the ArduinoCore-API layout seen on `main`; whether `cli()` and `sei()` compile there; the separate low-power and RTC libraries.
11. Whether a platform that references the STM32duino core inherits its variants and upload tool recipes without copying.
12. Whether Renode's existing STM32 peripheral models are register-compatible with a specific L4 or U5; whether its external-control peripherals can carry I2C; Wokwi's STM32 coverage; whether any published Renode-to-simavr or QEMU-to-simavr bridge exists.
13. Whether the ATtiny1634 USI or TWI peripheral keeps up with a faster controller's back-to-back transactions.
14. STM32 support in SdFat and the Adafruit libraries; how many deployment sketches rely on a 16-bit `int`.
15. The cost of `EEPROM.read()` on STM32duino's emulation when called 64 times at boot.
16. The Margay constraints (outline, pinout, 50 boards, build-anywhere goal) were taken from the task and the workspace memory index, not re-verified.

Not checked at all: `NW-Build/NOTES.md`; `MCP4725` and `TCA9534` (no `src/` directory); Project-Libelle and Project-Tally firmware; the Renode and QEMU source beyond file names and one summarized file; anything requiring a compile or a test run (none was run, and no software was installed); SimulIDE, Proteus, and Keil; ST's reference manuals and AN2606 as primary PDFs.
