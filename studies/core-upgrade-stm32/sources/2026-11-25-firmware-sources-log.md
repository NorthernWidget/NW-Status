STATUS: COMPLETE

# Sources log (every file and URL checked, dead ends included)

## Workspace files read (repository HEAD in parentheses)

- CLAUDE.md (workspace), NW_Core/CLAUDE.md, NW_Logger/CLAUDE.md, Okapi_Library/CLAUDE.md, Margay_Library/CLAUDE.md, NW-Tests/CLAUDE.md. DS3231_Logger has no CLAUDE.md (checked with `ls`).
- library.properties of NW_Core, NW_Logger, Okapi_Library, Margay_Library, DS3231_Logger.
- Okapi_Library/src/Okapi.cpp (754 lines, HEAD 9b4df75), read in full.
- Okapi_Library/src/Okapi.h (272 lines), read in full.
- NW_Logger/src/NW_Logger.cpp (1132 lines, HEAD 000ffce), read in full.
- NW_Logger/src/NW_Logger.h (572 lines), read in full.
- NW_Logger/src/NW_Message.h (275 lines), read in full.
- Margay_Library/src/Margay.cpp (619 lines, HEAD 63bbec9), read in full.
- DS3231_Logger/src/DS3231_Logger.cpp (300 lines, HEAD 4179b06) and DS3231_Logger.h (81 lines), read in full.
- NW_Logger/src/NW_Schedule.h and NW_TimeStamp.h, code lines read (comments filtered).
- Margay_Library/src/Margay.h, grep for AVR and type patterns only.
- NW_Core/src/NW_Device.cpp, NW_Pages.h, NW_BufferPrint.h, NW_Readings.h, NW_Report.h, NW_Sensor.h, NW_PlainSensor.h, NW_Error.h, NW_Device.h, NW_StandardNames.h: grep for width-, EEPROM-, flash-string- and Wire-sensitive constructs plus targeted reads (NW_Device.cpp:25-35, 70-105; NW_Pages.h:28-34, 84-108).
- NW-Tests/compile.py (89 lines) and NW-Tests/harness.py (32 lines), read in full; NW-Tests/results.md (dated 2026-11-11), read in full; `ls NW-Tests/sketches`.
- NW_Core/extras/test/run_library.sh, run.sh; NW_Logger/extras/test/run.sh; DS3231_Logger/extras/test/run.sh, read in full. NW_Core/extras/test/Arduino.h lines 19-21, 295-311, 425-452; NW_Core/extras/test/EEPROM.h in full.
- NW-Sim/CLAUDE.md lines 1-60.
- ~/Arduino/libraries listing and library.properties of Adafruit_ADS1X15 (2.5.0), Adafruit_BME280_Library (2.3.0), Adafruit_BusIO (1.17.4), Adafruit_Unified_Sensor (1.1.15). These are outside the workspace and are what compile.py's EXTRA default picks up (compile.py:30).
- SdFat/library.properties (version 2.2.2, architectures=*), `git -C SdFat log --oneline -1` = 57900b2, origin https://github.com/greiman/SdFat.git; `ls SdFat/src/SpiDriver`.
- Sensor and part libraries (NW_BME280, MCP3421, MS5803, NW_Thermistor, Apis_Library, Walrus_Library, Haar_Library, T9602_Library, Liasis_Library, Libelle_Library, Tally_Library, MaxBotix_Library, MCP23018, TP-Downhole_Library, MCP4725): library.properties architectures/depends lines; one regex scan of src/ for shifts into int, Wire.read into int, double, sizeof(int), requestFrom, SoftwareSerial, analogRead, EEPROM, String(), dtostrf, sprintf, PORTx, Serial1; targeted reads of MCP3421.cpp:76-120, Liasis.cpp:82-108, Libelle.cpp:60-78 and 190-200, Tally_I2C.cpp:125-147, MS5803.cpp:60-74, T9602.cpp:90-102, Apis.cpp:195-207, NW_BME280.cpp:45-62. Not read line by line: this is a scan, not an audit.
- A second scan of the same libraries for identifiers that CMSIS or the STM32 HAL define as macros (SET, RESET, ADC1, RTC, ...), and of the #define lines in the public headers.
- MCP4725/ (flat layout, no library.properties, origin NorthernWidget-Skunkworks/MCP4725): include lines only. ADS1115_Library/ (flat layout, "Basic template"): not used by the logger stack (Okapi uses Adafruit_ADS1015.h).
- SdFat/src/SpiDriver/SdSpiSTM32Core.cpp lines 1-60; SdFat/src/SdFatConfig.h selected defines; grep of SdFat/src for STM32 and __AVR__ conditionals.
- ~/Arduino/libraries/Adafruit_BusIO, Adafruit_ADS1X15, Adafruit_BME280_Library, Adafruit_Unified_Sensor: grep for architecture conditionals.
- Dead end: MCP4725 and ADS1115_Library have no library.properties, so there is no architectures line to cite for them.

## Web sources (fetched 2026-11-25 with curl or `gh api`; copies read from the session scratchpad, not kept)

Core repository https://github.com/stm32duino/Arduino_Core_STM32, pinned to release tag 3.1.0 (raw URLs of the form https://raw.githubusercontent.com/stm32duino/Arduino_Core_STM32/3.1.0/<path>):
- `gh api repos/stm32duino/Arduino_Core_STM32/releases` (release list with dates); `gh api repos/stm32duino/Arduino_Core_STM32` (default branch main, pushed 2026-11-24, license field NOASSERTION).
- `gh api repos/stm32duino/Arduino_Core_STM32/git/trees/3.1.0?recursive=1` (14928 paths, not truncated).
- .gitmodules, License.md (fetched, 47046 bytes, not yet read at this point), README.md, platform.txt, programmers.txt (empty), boards.txt (1040581 bytes; GenL4 menu lines only).
- cores/arduino/Arduino.h, wiring.h, wiring_digital.c, wiring_analog.c, WInterrupts.cpp, WSerial.h, avr/dtostrf.c, pins_arduino.h, pins_arduino_analog.h, wiring_time.c (fetched, not read), board.h (fetched, not read).
- libraries/EEPROM/src/EEPROM.h, utility/stm32_eeprom.h, utility/stm32_eeprom.c (read in full).
- libraries/Wire/src/Wire.h, Wire.cpp (grep only); libraries/IWatchdog/src/IWatchdog.h (grep), IWatchdog.cpp (fetched, not read); libraries/SPI/src/SPI.h (fetched, not read).
- variants/STM32L4xx/L475R(C-E-G)T_L476R(C-E-G)T_L486RGT/: boards_entry.txt, variant_generic.h, variant_generic.cpp, generic_clock.c.
Submodule https://github.com/stm32duino/ArduinoCore-API at commit bce6000b5b1aaa6cc15374ecdc0ba5c80136e93c (the commit the 3.1.0 tree pins at cores/arduino/api):
- Print.cpp, Print.h, Common.h, Compat.h, String.h, ArduinoAPI.h, Binary.h, deprecated-avr-comp/avr/pgmspace.h, interrupt.h, dtostrf.h.
Dead ends:
- https://raw.githubusercontent.com/stm32duino/Arduino_Core_STM32/main/cores/arduino/Print.cpp, .../avr/pgmspace.h, .../avr/interrupt.h, .../wiring_constants.h, .../wiring_analog.h, .../binary.h, .../LICENSE.md: HTTP 404. These files no longer exist in the core at 3.x; Print, pgmspace and the constants moved into the ArduinoCore-API submodule and the license file is License.md.
- https://api.github.com/repos/stm32duino/Arduino_Core_STM32/git/trees/main?recursive=1 by unauthenticated curl returned GitHub's error page; the same call through `gh api` worked.
Local, outside the workspace:
- ~/.arduino15/packages/NorthernWidget/hardware/avr/0.3.1/cores/MightyCore/Print.cpp:222 (the AVR printFloat, for comparison).

Further web sources (same date):
- https://raw.githubusercontent.com/stm32duino/Arduino_Core_STM32/3.1.0/License.md (lines 1-66 and 634-659 read).
- https://raw.githubusercontent.com/stm32duino/Arduino_Core_STM32/3.1.0/docs/API.md (lines 100-125, 375-400), docs/Upload-methods.md (first 90 non-blank lines), docs/Tools-menu.md (headings and the USB and U(S)ART tables), docs/customization/Custom-board-based-on-a-core.md (first 40 non-blank lines), docs/development/Add-a-new-variant/overview.md (lines 100-116), generic-variant.md and dedicated-board.md (headings and list items only), docs/FAQ.md and docs/Getting-Started.md (fetched; grep only).
- Listing of docs/ and its customization, development and libraries subdirectories through `gh api .../contents/docs?ref=3.1.0`. Dead end: `.../contents/docs/wiki` returns 404; the wiki content now lives in docs/ of the core repository.
- system/Drivers/STM32L4xx_HAL_Driver/Inc/stm32l4xx_hal_flash.h (FLASH_PAGE_SIZE lines 851-855), system/Drivers/CMSIS/Device/ST/STM32L4xx/Include/stm32l476xx.h, STM32U5xx/Include/stm32u575xx.h (:8148 FLASH_PAGE_SIZE 0x2000U), STM32L0xx/Include/stm32l072xx.h: grep for DATA_EEPROM_BASE and FLASH_PAGE_SIZE.
- variants/STM32L4xx/L475R(C-E-G)T_L476R(C-E-G)T_L486RGT/PeripheralPins.c: instance names in PinMap_UART_TX, PinMap_I2C_SDA, PinMap_SPI_MOSI.
- https://github.com/stm32duino/STM32LowPower at main (library.properties version 2.0.0): README.md read in full; src/STM32LowPower.h, STM32LowPower.cpp, low_power.c by grep and targeted reads (lines 884-896, 926-972). `gh api repos/stm32duino/STM32LowPower/releases`.
- https://github.com/stm32duino/STM32RTC at main (library.properties version 2.0.0): README.md headings and API lines by grep. `gh api repos/stm32duino/STM32RTC/releases`.
- https://github.com/stm32duino/STM32LowPower/issues/114 ("deepSleep() incompatibility with STM32duino USB support", closed 2024-10-10): body and comments read through `gh issue view`.
- `gh search issues --repo stm32duino/Arduino_Core_STM32 "USB CDC deepSleep"`: no results printed (dead end).
Further workspace files:
- ~/.arduino15/packages/arduino/hardware/avr/1.8.6/platform.txt:28 (AVR compiler flags). Dead end: the NorthernWidget AVR package's own platform.txt has no cpp.flags line; its boards use `build.core=arduino:arduino` (Arduino_Boards/NorthernWidgetAVR/boards.txt:110).
- Arduino_Boards/NorthernWidgetAVR/boards.txt lines 91-111 (NW1284p entry).
- NW-Provision/CLAUDE.md, NW-Provision/src/nw_provision/avrdude.py (grep), NW-Build/src/nw_build/cli.py (grep).
- NW-Device-Specification/LIBRARY-DESIGN.md (830 lines): grep for AVR, architecture, STM32, ARM, portability. It holds no statement about a second architecture.
- NW-Tests/.github/workflows/tests.yml:47 (`arduino-cli core install arduino:avr NorthernWidget:avr`).
- A third scan of all twenty libraries for struct images, pointer-to-integer casts, float printf formats, memcpy and EEPROM writes.
Not checked at all: TCA9534, NW-Sim sources, Project-Okapi firmware sketches and Deployments sketches, the Okapi schematic, any STM32 datasheet or reference manual, ST application notes, STM32CubeProgrammer documentation.

Final verification pass (same date):
- ~/.arduino15/packages/arduino/hardware/avr/1.8.6/cores/arduino/Arduino.h:101-102 (interrupts() and noInterrupts() on AVR).
- `gh api repos/stm32duino/Arduino_Core_STM32/contents/cores/arduino?ref=2.12.0` and `?ref=3.0.0` (the API layer before and after 3.0.0).
- Counts: F() uses in NW_Core and NW_Logger src (71); lines of the generic L476R variant_generic.h (228); variant directories under STM32L4xx (78) and STM32U5xx (52); total src lines of the five libraries (6223).
- ~/misc/wickert-voice/tools/spelling_check.py on the report: no hits. Em-dash count in both files: 0.
