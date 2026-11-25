# Sources log (tooling agent, 2026-11-25)

Every file and URL checked, dead ends included.

## Local files and commands

- `CLAUDE.md` (workspace), read in full via the session context.
- `.claude/skills/nw-verify/SKILL.md`, read in full. `.claude/` at the workspace holds only `skills/`; the hooks are in `~/.claude/hooks/` (`block-release.sh`, `nw-style-check.sh`, `spelling-check.sh`, `voice-thread.sh`), wired in `~/.claude/settings.json:30-52`.
- `NW-Sim/CLAUDE.md`, `NW-Sim/README.md` (lines 1-60), `src/nw_sim.c` (all), `src/parts/sensor_mcu.c` (1-120), `sensor_mcu.h`, `i2c_regs.h`, `src/boards/margay.c` (1-140 plus grep of all API lines), `tests/run.sh` (1-92 plus grep), `tests/in_the_loop.sh` (1-70). `git ls-files` (124 files), `wc -l`, and `grep -cE` symbol counts.
- `grep -rni okapi NW-Sim`: two prose hits, no board model.
- `NW-Provision/CLAUDE.md`, `src/nw_provision/avrdude.py` (all), `devices.py` (all), `cli.py` (all), `README.md` (grep, lines 3-152), `page0.py`/`page1.py`/`registry.py` (grep only), `tests/*.py` (counts by grep only, not read), `.github/workflows/tests.yml`.
- `NW-Registry/CLAUDE.md`, `README.md` (grep), `board_types.csv`, `groups.csv` (head), file list.
- `NW-Device-Specification/README.md`, `RELEASING.md`, `LIBRARY-DESIGN.md`: grep for EEPROM, avrdude, FW_COMMIT, AVR, ATmega, ATtiny, fuse, core names, PROGMEM, `F(`, `.hex`; read README 140-160, 250-262, 285. `DATA-FORMAT.md` checked later (see below).
- `NW-Tests/CLAUDE.md`, `compile.py` (lines 20-89), `harness.py` (all), `style_check.py` (1-40), `results.md`, `.github/workflows/tests.yml`; grep of all six scripts for `fqbn|avr|1284|attiny|.hex|board`.
- `NW-Build`: `README.md` (grep, ~90 matching lines read), `src/nw_build/devices.py` (all), `upload.py` (1-60), `build.py` (grep), line counts of all sources. `NOTES.md` not read.
- `Arduino_Boards`: `package_NorthernWidget_index.json`, `NorthernWidgetAVR/boards.txt` (all), `platform.txt` (1-40), `autotar.sh`, `README.md` (all), `bootloaderCompilation/optiboot/make1284p.sh`. `mod-Arduino_Boards`: `diff -rq` against Arduino_Boards, `git merge-base --is-ancestor`, `git status`.
- `optiboot`, `MightyCore`, `ATTinyCore`: top-level listing and `git log -2` only.
- `~/.claude/hooks/nw-style-check.sh` (1-60), `block-release.sh` (grep).
- `NW-Status/CLAUDE.md`, `nw_status.py` (55-110, 180-200, 395-430, grep), `nw_status_manual.csv` (grep).
- `Project-Okapi/README.md` (16-30, 78-90, 171-232, 370-395), `Project-Margay/README.md` (264-345), `Margay_Library/README.md` (12-16, 59-91), `Okapi_Library/README.md` and `CLAUDE.md` (head), `SetTime_GUI/README.md` (18-60) and `NW_Logger_TimeSet/*.pde` (grep), `NorthernWidget.github.io/_pages/tutorial.md` (headings and grep), `_pages/products.md` (grep: nothing relevant).
- Library scan for AVR constructs. Pattern: `#include <avr/`, `<util/`, `<EEPROM`, `EEPROM.`, `PCMSK|PCICR|PCINT|EICRA|EIMSK`, `ISR(`, `SMCR`, `sleep_`, `set_sleep_mode`, `power_*_enable/disable`, `wdt_`, `MCUSR`, `ADCSRA|ADMUX|ADCSRB`, `PRR`, `TWCR|TWBR|TWSR`, `PORTx|DDRx|PINx`, `TCCR|OCRn|TIMSK`, `SPCR`, `UCSR`, `__AVR`, `ARDUINO_ARCH`, `pgm_read`, `PROGMEM`, `PSTR(`, `_P(`, `digitalPinToInterrupt`, `analogReference`, `cli()`, `sei()`, `SREG`, `_BV(`, `F_CPU`. Run over `src/` of NW_Core, NW_Logger, Okapi_Library, Margay_Library, DS3231_Logger, MCP3421, MCP23018, NW_BME280, NW_Thermistor, MS5803, Walrus_Library, Apis_Library, Haar_Library, Libelle_Library, Liasis_Library, T9602_Library, Tally_Library, MaxBotix_Library. MCP4725 and TCA9534 have no `src/` and were not scanned (dead end for this pattern).
- Sensor firmware: `Project-Apis/Firmware/Apis_LiDAR_Firmware/Apis_LiDAR_Firmware.ino`, `Project-Walrus/Firmware/Walrus_I2C_5BA/Walrus_I2C_5BA.ino`, `Project-Haar/Firmware/Haar_Firmware/Haar_Firmware.ino` (grep for includes, logger names, FW_COMMIT, EEPROM). Project-Libelle and Project-Tally firmware: located, not read.
- `NW_Core/src/NW_Device.cpp` (60-112), `NW_Device.h` (grep), `NW_Pages.h` (grep), `NW_Logger/src/NW_Logger.cpp` (83-108 and grep), `NW_Logger.h` (grep), `Okapi_Library/src/Okapi.cpp` and `Okapi.h` (grep), `Margay_Library/src/Margay.cpp` (grep).

## URLs

- https://www.qemu.org/docs/master/system/arm/stm32.html : STM32 machines, supported and missing devices.
- https://www.qemu.org/docs/master/system/arm/b-l475e-iot01a.html : L475 board, supported and missing lists.
- https://raw.githubusercontent.com/qemu/qemu/master/hw/arm/stm32l4x5_soc.c : implemented and unimplemented peripherals (via a summarizing fetch; not read raw).
- https://www.qemu.org/docs/master/system/target-avr.html : QEMU AVR scope.
- https://renode.readthedocs.io/en/latest/introduction/supported-boards.html : read first 100000 of 590736 characters only; superseded by the GitHub listings below.
- https://api.github.com/repos/renode/renode/contents/platforms/cpus and `/platforms/boards` : file listings.
- https://api.github.com/repos/renode/renode-infrastructure/git/trees/master?recursive=1 : file listing (names only; no file read).
- https://api.github.com/repos/renode/renode-infrastructure/contents/src/Emulator/Cores : CPU architectures.
- https://renode.readthedocs.io/en/latest/tutorials/co-simulating-custom-hdl.html : co-simulation.
- Web search "Renode STM32L4 platform repl ..." : no L4 platform found; results list included https://nuttx.apache.org/docs/latest/guides/renode.html (not opened).
- https://docs.wokwi.com/guides/stm32 : HTTP 404. Dead end.
- https://raw.githubusercontent.com/stm32duino/Arduino_Core_STM32/main/ : `platform.txt`, `boards.txt` (1040581 bytes), `libraries/Wire/src/Wire.h`, `libraries/EEPROM/src/EEPROM.h`, `libraries/EEPROM/src/utility/stm32_eeprom.h`, `stm32_eeprom.c`, `libraries/EEPROM/README.md`, `README.md`. Saved under the scratchpad `stm32-tooling/dl/`. 404 (dead ends): `libraries/SrcWrapper/inc/stm32_eeprom.h`, `libraries/SrcWrapper/src/stm32/stm32_eeprom.c`, `cores/arduino/avr/pgmspace.h`, `cores/arduino/wiring_analog.h`, `cores/arduino/api/deprecated-avr-comp/avr/pgmspace.h` (the `api` directory is a submodule), `cores/arduino/avr/interrupt.h`, `cores/arduino/stm32/analog.h`.
- https://api.github.com/repos/stm32duino/Arduino_Core_STM32/releases/latest : tag 3.1.0, published 2026-11-12.
- https://api.github.com/repos/stm32duino/Arduino_Core_STM32/contents/cores/arduino , `/cores/arduino/avr` , `/cores/arduino/api` , `/cores/arduino/stm32` , `/libraries` : listings. The recursive tree request failed (empty response). Dead end.
- https://raw.githubusercontent.com/stm32duino/Arduino_Tools/main/stm32CubeProg.sh : upload script.
- https://raw.githubusercontent.com/arduino/ArduinoCore-API/master/api/deprecated-avr-comp/avr/pgmspace.h and the directory listing of `api/deprecated-avr-comp/avr`.
- https://github.com/stm32duino/Arduino_Core_STM32/wiki/Add-a-new-variant-(board) : variant procedure.
- https://github.com/stm32duino/Arduino_Core_STM32/wiki/Upload-methods : timeout. Dead end.
- https://stm32duino.github.io/ : redirect only; https://stm32duino.github.io/latest/upload_methods.html : HTTP 404. Dead ends.
- https://arduino.github.io/arduino-cli/latest/platform-specification/ : redirect; https://arduino.github.io/arduino-cli/1.6/platform-specification/ : core reference, boards.local.txt, platform.local.txt.
- Web search on RM0351 (L4 OTP, UID, AN2606): https://stm32.dirba.io/rm0351-stm32l47-48-49-4a/49-device-electronic-signature/ (third-party mirror), https://community.st.com/stm32-mcus-security-36/stm32l476-otp-area-security-policy-question-163046 , AN2606 at st.com (seen in results; not opened).
- Web search on RM0456 (U5 OTP, UID, flash): https://stm32.dirba.io/rm0456-stm32u5/07-embedded-flash-memory-flash/ , https://stm32.dirba.io/rm0456-stm32u5/76-device-electronic-signature/ (third-party mirrors), https://st.com/resource/en/product_training/stm32u5-memory-flash.pdf (seen in results; not opened).
- Web search on stlink, pyOCD, OpenOCD: https://www.github.com/stlink-org/stlink/blob/testing/doc/supported_devices.md (seen in results; not opened). pyOCD and OpenOCD configuration: not found. Dead end.
- https://dfu-util.sourceforge.net/dfuse.html : DfuSe use and modifiers.

## Local, later additions

- `NW-Sim`: `git log` first and last dates, commit counts for the sleep and second-core files.
- `NW-Registry/units/okapi.csv` (16 lines) and `units/margay.csv` (227 lines): `grep -c .` only.
- `NW-Tests/sketches/Walrus_Margay` against `Walrus_Okapi`: `diff`.
- `Deployments/`: counts of `.ino` files including `Margay.h` or `Okapi.h`, and of files with raw AVR constructs.
- `NW-Device-Specification/README.md` lines 236-250 (Block 2), 974 (Okapi FRAM); `Project-Okapi/README.md:161`; `DATA-FORMAT.md` (grep: 0 matches for avr, eeprom, atmega, 1284).
