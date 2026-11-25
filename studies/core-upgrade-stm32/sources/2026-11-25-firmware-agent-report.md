STATUS: COMPLETE

# Firmware and library study: Okapi (and later Margay) on STM32L4 or STM32U5 with the STM32duino core

Date: 2026-11-25. Read-only study from source code and published documentation. Nothing was compiled, installed or run on hardware. The owner has not decided to do this port; this report records what a port would touch and what it would change.

Layout: sections 1 to 6 answer the six questions in order, facts only. Section 7 lists what needs a trial compile, section 8 what is UNVERIFIED, section 9 what was not checked. Section 10 is the Assessment. The appendix holds the working notes in the order they were made, with the same evidence in rawer form. The companion file `2026-11-25-firmware-sources-log.md` lists every file and URL.

Versions read: NW_Core da46f8a, NW_Logger 000ffce, Okapi_Library 9b4df75, Margay_Library 63bbec9, DS3231_Logger 4179b06, SdFat 2.2.2 (57900b2); STM32duino core release 3.1.0 (published 2026-11-12) with its ArduinoCore-API submodule at bce6000; STM32LowPower 2.0.0; STM32RTC 2.0.0.

One fact frames everything below. The sensors' firmware stays on AVR, but every sensor's Arduino library is compiled into the logger sketch. On an STM32 Okapi all of those libraries compile for ARM, so "sensors stay on AVR" does not keep the sensor libraries out of the port.

## 1. Inventory of AVR dependencies, by seam

Difficulty scale used in the tables: "small" is a few lines with a direct equivalent; "moderate" needs a design choice or a per-board hook; "large" changes structure or tooling.

### 1.1 Sleep and wake

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| NW_Logger.h | 17 | `#include <avr/sleep.h>` | None; the header does not exist in the core | small |
| NW_Logger.h | 19 | `#include <avr/power.h>` | None; the header does not exist in the core | small |
| Margay.h | 17-19 | The same three AVR includes | None | small |
| NW_Logger.h | 410 | `virtual void sleepNow() = 0`, the existing per-board hook | Keep; a board fills it | none |
| NW_Logger.cpp | 521-523 | run() calls sleepNow() and continues after it returns | Works with a RAM-retaining stop mode | none for stop mode |
| Okapi.cpp | 654-662 | Saves ADCSRA, selects SLEEP_MODE_PWR_DOWN, clears ADEN, disables brown-out detection, sei(), sleep_cpu() | STM32LowPower `LowPower.deepSleep()` (Stop 2 on L4) | moderate |
| Okapi.cpp | 669-671 | After wake: turnOnSDcard(), `ADCSRA = 135`, `Serial.begin(38400)` | SD re-begin and Serial.begin() stay; the ADC line goes | small |
| Margay.cpp | 577-587 | The same sleep sequence | The same | moderate |
| NW_Logger.cpp | 131 | attachInterrupt on RTCInt, FALLING: the DS3231 alarm is the wake source | `LowPower.attachInterruptWakeup(pin, cb, FALLING, DEEP_SLEEP_MODE)` | small |
| NW_Logger.cpp | 22-30 | `ISR(PCINT0_vect)`: log button by pin-change interrupt | attachInterrupt on the button pin (any pin has EXTI) | small |
| NW_Logger.cpp | 136-138 | PCMSK, PCIFR, PCICR writes that enable that pin-change interrupt | attachInterrupt | small |

STM32LowPower facts (its README): `deepSleep()` retains memory and supply ("Memories and voltage supplies are retained"); `shutdown()` does not ("memory content are lost and system basically reboots"; "The board will restart when exit shutdown mode"). In `SHUTDOWN_MODE` only dedicated wakeup pins work ("In case of SHUTDOWN_MODE only, Wakeup pin capability is activated"). low_power.c:845-852 enters Stop 2 where the part has it; :926-972 enters Shutdown, or Standby when the RTC is in use without LSE.

### 1.2 Watchdog

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| NW_Logger.h | 18 | `#include <avr/wdt.h>` (no wdt_ call is made anywhere in the five libraries; grep) | Delete the include | small |
| NW_Logger.cpp | 745-750 | resetWDT(): 5 microsecond pulse on WDHold to an external TPL5010 | Portable as written | none |
| Okapi.cpp | 26-37 | Comment: the Okapi board has no hardware watchdog for the MCU; `wdtSeconds = 0` | The core's IWatchdog library is available (begin, reload, isReset) | design choice |

### 1.3 Persistent storage (EEPROM and the Page 0 identity block)

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| NW_Pages.h | 9 | `#include <EEPROM.h>` | The core ships an EEPROM library with the same class | none to compile |
| NW_Pages.h | 32-33 | loadStored(): 64 `EEPROM.read()` calls | Same call; each read copies the whole emulation page to RAM first | none to compile |
| NW_Logger.h | 20 | `#include <EEPROM.h>` | Same | none |
| NW_Logger.cpp | 42-54 | Page 0 at `EEPROM.length() - 64`; serial number bytes read one at a time | length() is the flash page size (2048 on most L4, 8192 on U5) | none to compile |
| NW-Provision avrdude.py | 37-54 | Reads and writes the EEPROM image with `avrdude -U eeprom:...` | No equivalent; a new back end is needed | large (tooling) |
| NW-Build cli.py | 82-175 | EESAVE fuse handling so an ISP upload keeps the EEPROM | No fuse; whether an upload erases the last flash page is UNVERIFIED | moderate (tooling) |

No library in the stack writes the EEPROM (scan for `EEPROM.(put|get|write|update)` found none), so the logger only reads the emulated page.

### 1.4 Interrupts

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| NW_Logger.cpp | 1096-1099 | cli()/sei() around the read (and optional reset) of the 16-bit counter | noInterrupts()/interrupts(); cli and sei are not defined in the core | small |
| NW_Logger.cpp | 1107-1109 | cli()/sei() around the counter write | Same | small |
| Okapi.cpp | 659 | sei() before sleep | interrupts() or nothing | small |
| Margay.cpp | 582 | sei() before sleep | Same | small |
| NW_Logger.cpp | 134, 155, 507 | attachInterrupt(digitalPinToInterrupt(pin), fn, FALLING) | Same call compiles; digitalPinToInterrupt(p) returns p | none |
| NW_Logger.cpp | 1068 | detachInterrupt() inside the ISR | Same call | none |

### 1.5 ADC

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| Margay.cpp | 191 | `ADCSRA = 0b10000111` (enable, slowest clock) | None needed; sampling time is a build setting | small |
| Margay.cpp | 357 | The same write before a battery read | Same | small |
| Margay.cpp | 361-371 | analogRead() of two channels, scaled by 1023 and 3.3 V | analogRead() defaults to 10 bits in this core, so the scaling holds | none to compile |
| NW_Logger.cpp | 267 | `randomSeed(analogRead(A7))` | Needs an A7 in the board variant | small |
| NW_Logger.h | 567 | `byte keep_ADCSRA` | Remove or guard | small |
| Okapi.cpp | 654, 656, 670 | ADCSRA save, ADEN clear, `ADCSRA = 135` | Remove; Okapi measures with external I2C ADCs | small |

### 1.6 Direct port access

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| Okapi.cpp | 528-553 | powerAuto(): DDRC, PORTC and PINC drive PC2 and PC3 and read PC7 to pick a power rail | pinMode/digitalWrite/digitalRead on the three pins | moderate |
| Okapi.cpp | 555-563 | powerAux(): DDRC and PORTC set PC2 and PC3 from a 2-bit state | Two digitalWrite calls | small |
| Okapi.cpp | 713-714 | `SPCR = 0; power_spi_disable();` before sleep | `SPI.end()` | small |
| Okapi.cpp | 745-746 | `power_spi_enable(); SPCR = keep_SPCR;` after wake | `_sd.begin()` already follows at :752 | small |
| Margay.cpp | 606-607, 615-616 | The same SPCR and power_spi lines | Same | small |
| NW_Logger.cpp | 301 | `keep_SPCR = SPCR` after the card test | Remove or guard | small |
| NW_Logger.h | 55-57 | cbi() macro on _SFR_BYTE | Remove; note the core defines its own cbi with another meaning (wiring.h:97-99) | small |
| Okapi.cpp | 685-693 | pinMode(8, 9, 16, 17, INPUT) by raw ATmega1284P pin number (RX0, TX0, SCL, SDA) | Named pins from the variant | small |
| Margay.cpp | 596-599 | The same four raw pin numbers | Same | small |
| Okapi.h | 200-234 | About twenty pin numbers as member initializers, in MightyCore numbering | A custom variant can keep the numbers or the table is revalued | moderate |

powerAuto() is the one place where the port-register form may carry intent: it writes both rail-select bits in a single PORTC write (Okapi.cpp:531-539), and its comments record a measured 1.4 ms rail rise covered by a 2 ms delay (:534). Two separate digitalWrite calls change the pins one after the other.

### 1.7 Timing

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| NW_Logger.cpp | 465, 484, 540 | Cycle time as a difference of millis() in uint32_t | Same | none |
| NW_Logger.cpp | 748 | delayMicroseconds(5) | Same | none |
| Okapi.cpp | 752 | `_sd.begin(SD_CS, SD_SCK_MHZ(8))` | Same call; see 2.12 | none to compile |
| Margay.cpp | 618 | The same SD begin | Same | none to compile |

No F_CPU, timer register or SPI/TWI register use was found in the five libraries (grep for F_CPU, TCCR, OCR, TIMSK, SPSR, SPDR, TWBR, TWSR, UCSR, EIMSK, EICRA: no hits).

### 1.8 Serial ports

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| Okapi.cpp | 81, 671 | Serial.begin(38400) at start and after each wake | Same call | none |
| Okapi.cpp | 691 | Serial.end() before sleep | Same call (and required before deepSleep when Serial is USB CDC, see 4.4) | none |
| Okapi.cpp | 466-476 | The backhaul: rows printed to Serial between "START BACKHAUL" and "END BACKHAUL" for the Feather | A hardware UART object; cannot be the USB port | moderate |
| NW_Logger.cpp | 83-114 | serialTimeSet(): 100 ms wait, then a time stamp read from Serial | Works on a UART; on USB CDC the host port may not exist yet | moderate |
| Margay.cpp | 182 | Serial.begin(38400) | Same | none |
| Maxbotix.cpp | 56, 94, 127 | Serial1 for the sensor | Serial1 exists if the variant enables it | small |

On Okapi one `Serial` is both the debug console and the telemetry link. Under STM32duino `Serial` is a build-menu choice between a UART and USB CDC (WSerial.h:22-26; docs/Tools-menu.md), so the two roles need separate objects if USB is used.

### 1.9 Program-memory strings

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| NW_Logger.h | 16 | `#include <avr/pgmspace.h>` | Resolves to the core's shim | none |
| NW_Message.h | 82-101 | Twenty PROGMEM strings | PROGMEM is empty; const data stays in flash | none |
| NW_Message.h | 111-132 | PROGMEM table of { band, word pointer } | Same | none |
| NW_Message.h | 137, 272 | pgm_read_byte, pgm_read_ptr | Defined by the shim | none |
| NW_Core and NW_Logger | 71 uses (grep count) | F() | Defined by the core | none |
| DS3231_Logger.h | 20-24 | `#ifdef __AVR__` include, else `#define snprintf_P snprintf` | Redefines the shim's snprintf_P macro | small |
| DS3231_Logger.cpp | 115-146 | snprintf_P with PSTR | Shim defines both | none |

### 1.10 Reset-cause handling

None exists. A grep for MCUSR and WDTCSR in the five libraries finds nothing. Nothing to port. STM32 offers reset flags (`__HAL_RCC_GET_FLAG`, docs/API.md "Remembering variables across resets") and `IWatchdog.isReset()`.

### 1.11 Bootloader and upload assumptions

| File | Line | What it does | STM32duino equivalent | Difficulty |
|---|---|---|---|---|
| Arduino_Boards/NorthernWidgetAVR/boards.txt | 93-97 | Upload by avrdude, protocol arduino, 57600 baud (a serial bootloader) | STM32CubeProgrammer over SWD, the ROM UART bootloader or the ROM USB DFU bootloader | large (user workflow) |
| Arduino_Boards/NorthernWidgetAVR/boards.txt | 99-105 | Fuses and the NW1284p.hex bootloader, burned by avrdude | No bootloader to burn; the ROM bootloader is in the part | removes a step |
| Arduino_Boards/NorthernWidgetAVR/boards.txt | 109 | 8 MHz clock | Clock tree set in the variant's SystemClock_Config() | moderate |
| NW-Tests/compile.py | 23 | Default FQBN NorthernWidget:avr:NW1284p | A second FQBN | see 5.4 |
| NW-Tests/.github/workflows/tests.yml | 47 | CI installs arduino:avr and NorthernWidget:avr | Also the STM32 platform | small |

## 2. Silent differences (code that compiles and behaves differently)

| No. | File | Line | Construct | On AVR | On 32-bit ARM |
|---|---|---|---|---|---|
| 2.1 | Libelle.cpp | 71-73 | `int MSB, LSB; ((MSB << 8) \| LSB) * 0.0039` | 16-bit int wraps, so the ADXL343's signed reading is negative when it should be | 32-bit int holds 0 to 65535, so every negative acceleration reads as a large positive one |
| 2.2 | NW_Logger.cpp | 153-154 | `pinMode(pin, INPUT); digitalWrite(pin, HIGH);` | Enables the internal pull-up on the counter input | No pull-up; the input floats (core wiring_digital.c: only pinMode sets pulls) |
| 2.3 | DS3231_Logger.cpp | 195 | `setAlarm(unsigned int Seconds)` called with an unsigned long interval (NW_Logger.cpp:462, 470, 489, 512) | Interval truncated to 16 bits: 86400 arrives as 20864 | Full value arrives; the day term at :233 becomes nonzero |
| 2.4 | Margay.cpp, Okapi.cpp | 423-425, 144-152 | `out.print(float)` | printFloat arithmetic in 4-byte double | Same algorithm in 8-byte double; the last printed digit can differ for values near a rounding boundary |
| 2.5 | NW_BME280.cpp, Apis.cpp | 54-58, 695-697 | dtostrf() | avr-libc implementation | The core's own implementation (cores/arduino/avr/dtostrf.c) |
| 2.6 | Margay.cpp | 371, 393, 207-208, 506-513 | float expressions with double literals (`1023.`, `100.0`, pow(x, 2)) | Evaluated in 4-byte arithmetic | Evaluated in 8-byte double, rounded once; last-bit differences possible |
| 2.7 | T9602.cpp, Liasis.cpp, Libelle.cpp, MCP3421.cpp | 100, 38-71, 81-82, 118 | The same pattern in sensor libraries | Same | Same |
| 2.8 | NW_Readings.h | 105-106 | `sqrt()` in float statistics | float sqrt | Possibly double sqrt, then one rounding |
| 2.9 | Okapi.h | 28 | `#define EXTERNAL 1` | Coexists with the AVR core's analog-reference names | The core defines `EXTERNAL 0` (wiring.h:85); Okapi's value replaces it |
| 2.10 | NW_Logger.h | 55-57 | `#ifndef cbi` | Defines the AVR cbi | The core's cbi(reg, bitmask) is already defined with a different meaning, so the guard keeps the core's |
| 2.11 | NW_Logger.cpp | 401-424 | analogWrite() to three LED pins | 0 and 255 are plain digital writes; other values are timer PWM near 490 Hz or 980 Hz (UNVERIFIED frequency) | Hardware PWM at 1000 Hz if the pin has a timer channel; otherwise a digital write thresholded at half scale (wiring_analog.c:259-271) |
| 2.12 | Okapi.cpp, Margay.cpp | 752, 618 | `SD_SCK_MHZ(8)` | An 8 MHz AVR cannot clock SPI above F_CPU/2, so the card runs at 4 MHz (UNVERIFIED: AVR SPI limit from the datasheet, not read here) | 8 MHz is granted |
| 2.13 | NW_Logger.cpp | 42-48 | `EEPROM.length() - 64` | 4096 - 64 on the ATmega1284P | 2048 - 64 on most L4 parts; 8192 - 64 on U5 (flash page size) |
| 2.14 | NW_Logger.cpp | 1085-1100 | cli/sei guard justified by a two-instruction 16-bit read | Needed for the read | The read is atomic; the read-then-reset pair still needs a guard |
| 2.15 | NW_Logger.cpp | 807 | 32-byte Wire read | Fills the AVR Wire buffer exactly | Buffer minimum is 32 and grows on the heap (Wire.h:45; Wire.cpp:431-455) |
| 2.16 | Liasis.h | 29-32 | `#define ADC0` to `ADC3` | No conflict | CMSIS device headers define ADC1 and ADC2 as peripheral pointers; redefinition |

Checked and found equal on both architectures: MCP3421.cpp:93-101, Liasis.cpp:83-106, Tally_I2C.cpp:143-147, MS5803.cpp:72, Apis.cpp:199-206, Walrus_I2C.cpp:113-124, Haar.cpp:87-95, NW_Pages.h:64, 98, 100-104, NW_Device.cpp:167, 203, every millis() difference found, LED_Color()'s arithmetic (now cast to uint32_t), NW_Schedule.h (all uint32_t), NW_TimeStamp.h (char compared only against digits and whitespace).

Looked for and not found: `sizeof(int)` or `sizeof(long)` dependence; a struct or union written to the bus, the card or EEPROM as an image (register maps are byte arrays built by shifts: NW_Pages.h:88-99); pointer-to-integer casts; `%f` in any printf format; code that tests a `char` for sign. These were regex scans over twenty libraries, not a line-by-line audit.

Harness note: the host harness already runs with 32-bit int and 8-byte double, and its Print stub copies the AVR printFloat algorithm (NW_Core/extras/test/Arduino.h:429-451). The recorded baselines therefore show what the ARM build would print, not what the AVR build prints, wherever 2.4 applies.

## 3. Third-party dependencies

| Library | Where the logger stack uses it | STM32 support | Evidence |
|---|---|---|---|
| SdFat 2.2.2 (greiman) | NW_Logger.h:26 | Yes, explicit | library.properties `architectures=*`; src/SpiDriver/SdSpiSTM32Core.cpp:25-27 "Driver for: https://github.com/stm32duino/Arduino_Core_STM32", keyed on STM32_CORE_VERSION; SdFatConfig.h:428-434 |
| Wire | NW_Logger.h:14 and every sensor library | Yes, part of the core | libraries/Wire in the 3.1.0 tree |
| SPI | NW_Logger.h:15 | Yes, part of the core | libraries/SPI in the 3.1.0 tree |
| EEPROM | NW_Pages.h:9; NW_Logger.h:20 | Yes, as flash emulation on L4 and U5 | libraries/EEPROM/src/utility/stm32_eeprom.c |
| avr/pgmspace.h | NW_Logger.h:16 | Shim | ArduinoCore-API deprecated-avr-comp/avr/pgmspace.h; platform.txt:42 |
| avr/sleep.h | NW_Logger.h:17; Margay.h | No | Absent from the 3.1.0 tree listing |
| avr/wdt.h | NW_Logger.h:18; Margay.h | No | Absent from the 3.1.0 tree listing |
| avr/power.h | NW_Logger.h:19; Margay.h | No | Absent from the 3.1.0 tree listing |
| Adafruit_ADS1X15 2.5.0 | Okapi.h:8 (`Adafruit_ADS1015.h`) | Generic (no architecture-specific code in its I2C path) | `architectures=*`; grep finds no AVR conditionals |
| Adafruit BusIO 1.17.4 | Through the two Adafruit libraries | Yes | `architectures=*`; Adafruit_SPIDevice.cpp:157 `#elif defined(STM32)` |
| Adafruit BME280 Library 2.3.0 | NW_BME280.h:20 | Generic | `architectures=*`; no architecture conditionals found |
| Adafruit Unified Sensor 1.1.15 | Through Adafruit BME280 | Generic | `architectures=*` |
| MCP4725 (NorthernWidget-Skunkworks fork) | Okapi.h:9 | Generic | Includes only Arduino.h and Wire.h (MCP4725.h:21-26); no library.properties to cite |
| MCP23018 | Okapi.h:10 | Generic | `architectures=*`; includes only Arduino.h |
| MCP3421 | Margay.h | Generic | `architectures=*` |
| NW_BME280 | NW_Logger.h:27 | Generic | `architectures=*`; uses dtostrf (see 2.5) |
| DS3231_Logger | NW_Logger.h:25 | Generic, with 2.3 and the snprintf_P redefinition | `architectures=*`; DS3231_Logger.h:20-24 |

"Generic" means no evidence of an STM32 test by the library's authors was found, and none was looked for on the web; the claim rests on the absence of architecture-specific code in the copy read.

NW_Logger's own library.properties says `architectures=avr`.

## 4. STM32duino facts, from its repositories

4.1 EEPROM emulation (libraries/EEPROM/src/utility/stm32_eeprom.c and .h at 3.1.0). Parts without a data EEPROM (`DATA_EEPROM_BASE` is absent from stm32l476xx.h and stm32u575xx.h, present in stm32l072xx.h) use the last page of program flash: `FLASH_BASE_ADDRESS = (FLASH_END + 1) - FLASH_PAGE_SIZE`. A static RAM buffer mirrors it: `static uint8_t eeprom_buffer[E2END + 1]` with `E2END = FLASH_PAGE_SIZE - 1`. The page size is 0x800 (2048 bytes) on most L4 parts and 0x1000 on the L4+ parts (stm32l4xx_hal_flash.h:851-855), and 0x2000 (8192 bytes) on U5 (stm32u575xx.h:8148). Cost per write: `eeprom_write_byte()` changes one byte in the buffer and calls `eeprom_buffer_flush()`, which erases the page and programs all of it again. There is no wear leveling, so one `EEPROM.write()` is one erase cycle of that page. Cost per read: `eeprom_read_byte()` calls `eeprom_buffer_fill()`, a memcpy of the whole page, then returns one byte. The buffered functions (`eeprom_buffered_write_byte()` and one `eeprom_buffer_flush()`) write many bytes for one erase. RAM cost: one page (2 kB or 8 kB) whenever the library is linked.

4.2 Low power (STM32LowPower README and src/low_power.c at 2.0.0). API: `begin()`, `idle(ms)`, `sleep(ms)`, `deepSleep(ms)`, `shutdown(ms)`, `attachInterruptWakeup(pin, callback, mode, LowPowerMode)`, `enableWakeupFrom(Uart*, cb)`, `enableWakeupFrom(STM32RTC*, cb, data)`; I2C wakeup is "Currently not available". deepSleep is a Stop mode with memory retained (Stop 2 where available: low_power.c:845-852) and the clock restored on exit (`SystemClock_ConfigFromStop()`, :865). shutdown is Shutdown or Standby and the board restarts on exit. An RTC wake needs LSE or LSI; Shutdown with the RTC needs LSE (README "Important" note; low_power.c:957-963). The SysTick is suspended during Stop (:774), so millis() does not advance while asleep. The library requires core 3.x and STM32RTC 2.x for its 2.x versions (README "Requirement"); library.properties `depends=STM32duino RTC`.

4.3 RTC (STM32RTC README at 2.0.0). Clock sources LSI, LSE or HSE (`setClockSource`); two alarms (`ALARM_A`, `ALARM_B`) with `setAlarmTime`, `setAlarmEpoch`, `enableAlarm(MATCH_...)`, `attachInterrupt`; alarm month and year "not supported by STM32 RTC architecture"; the time survives a reboot unless `begin(true)` resets it.

4.4 USB CDC Serial across sleep. `Serial` is USB only with the menu option "CDC (generic 'Serial' supersede U(S)ART)" (docs/Tools-menu.md). STM32LowPower has no USB handling (a case-insensitive grep for "usb" in its three source files finds nothing). Issue 114 on STM32LowPower (closed 2024-10-10) reports that with that option and no cable attached at setup, `deepSleep()` returned after one or two milliseconds; the maintainer's fix was `Serial.end()` before `deepSleep()` and `Serial.begin()` after. A second user in the same thread reported about 6 mA of extra draw until `Serial.end()` was called. Both are user reports on an L433 board with core 2.8.1, not measurements made here. The Tools-menu page also warns that enabling USB "may conflict with the SWD/JTAG pins".

4.5 Watchdog (libraries/IWatchdog/src/IWatchdog.h). `IWatchdog.begin(timeout_us, window_us)`, `set()`, `get()`, `reload()`, `isEnabled()`, `isReset(clear)`, `clearReset()`. The maximum timeout is `((256*1000000)/LSI_VALUE)*IWDG_RLR_RL` microseconds (:30-32).

4.6 Custom board. A variant is `variant_<BOARD>.h`, `variant_<BOARD>.cpp` (the `digitalPin[]` and `analogInputPin[]` arrays), `PeripheralPins.c`, `PinNamesVar.h`, `generic_clock.c` (`SystemClock_Config()`), `ldscript.ld` and a `boards_entry.txt` block for boards.txt (docs/development/Add-a-new-variant/overview.md "Generated variant files"; the L476R directory in the tree). The 3.1.0 tree holds 78 variant directories under variants/STM32L4xx and 52 under variants/STM32U5xx (counted from the tree listing). A separate vendor platform can hold only `boards.txt` and a `variants/` directory and name the STM32 core with `build.core=STM32:arduino` (docs/customization/Custom-board-based-on-a-core.md), which is how NorthernWidget:avr already rides on arduino:avr (boards.txt:110).

4.7 Upload (docs/Upload-methods.md; boards.txt:14497-14525). Methods: STM32CubeProgrammer over SWD (ST-Link), J-Link, Serial (ROM bootloader) or DFU (ROM USB bootloader); Black Magic Probe; OpenOCD. STM32CubeProgrammer "have to be installed manually as it is not provided through the tools packages". Serial and DFU require restarting the part "in 'native bootloader' mode and rely on Boot pins".

4.8 PROGMEM and pgmspace. Covered in 1.9: empty PROGMEM, pass-through PSTR and pgm_read_ macros, F() and __FlashStringHelper present.

4.9 License and cadence. License.md: LGPL 2.1 for the Arduino-derived core and most bundled libraries; BSD 3-Clause for the ST HAL, the variants and stm32_eeprom; Apache 2.0 for CMSIS device files; MIT for a few files; and ST's SLA0044 "Ultimate Liberty" license for the USB device middleware and parts of libraries/USBDevice. License.md states that "SLA0044 is not an open source license" and that "No use, reproduction or redistribution may be done in any manner that would subject the software to any Open Source Terms (GPL, EPL, Apache, BSD, MIT or any license requiring the distribution of the source code)". STM32LowPower and STM32RTC report no SPDX license through the GitHub API (their license files were not read). Releases: 2.5.0 2023-03-30, 2.6.0 2023-07-05, 2.7.0 2023-11-16, 2.8.0 2024-06-27, 2.9.0 2024-11-22, 2.10.0 2025-03-13, 2.11.0 2025-07-28, 2.12.0 2025-12-16, 3.0.0 2026-07-23, 3.1.0 2026-11-12. The 3.0.0 release moved the Arduino API into an ArduinoCore-API submodule (.gitmodules; the 2.12.0 listing of cores/arduino holds its own Print.cpp, WString.cpp and wiring_constants.h and no api entry, the 3.0.0 listing has the api entry), and STM32LowPower and STM32RTC each issued a 2.0.0 the day after (2026-07-24) that requires core 3.x.

4.10 Compiler. gnu++17, -Os, -fno-rtti, -fno-exceptions, newlib nano without float printf by default (platform.txt:74, 102, 155, 157; boards.txt:19430-19431). L4 builds use `-mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard` and U5 `cortex-m33`, `fpv5-sp-d16` (boards.txt:13612-13614, 14999-15001): a single-precision FPU, so `float` is hardware and `double` is software. The Arduino AVR platform compiles with `-std=gnu++11 -fpermissive ... -Wno-error=narrowing` (~/.arduino15/packages/arduino/hardware/avr/1.8.6/platform.txt:28); the STM32 platform has neither of those two relaxations.

## 5. Dual-architecture maintenance

### 5.1 Where the existing design already has the seam

NW_Logger is a base class with board hooks: `beginBoard()`, `readOnBoard()`, `sleepNow()`, `addDataPoint()`, `afterLogEvent()` are virtual and filled by Margay and Okapi (NW_Logger.h:97, 326, 409-411). Sleep, rail switching, the SD power cycle and the on-board ADC are already inside those hooks, in the board libraries. What is architecture-bound inside NW_Logger itself is small: three AVR includes, the cbi macro, the PCINT ISR with its three register lines, `keep_SPCR`/`keep_ADCSRA`, and two cli/sei pairs.

### 5.2 Three ways to serve both architectures

(a) Compile-time seams in place. `#if defined(__AVR__)` around the AVR includes, the PCINT block and the two register members; `noInterrupts()`/`interrupts()` replace cli/sei everywhere (both exist on AVR). Board libraries carry their own `#if` blocks if a board exists on both MCUs.

(b) A small hardware file per architecture. For example `NW_Hal_avr.h` and `NW_Hal_stm32.h` in NW_Logger, each defining the same few functions: enter low power, attach the button wake, guard a critical section, read the stored 64 bytes. NW_Logger.cpp and the board libraries call those names. Arduino compiles every .cpp under src/ for every sketch, so a per-architecture .cpp must wrap its whole body in an architecture test; header-only inline functions avoid that (the workspace CLAUDE.md records the same property for NW_Core).

(c) Separate board libraries. Okapi on STM32 becomes its own library (or Okapi_Library becomes STM32-only if the AVR Okapi is retired; the workspace notes call Okapi a prototype with no deployed units), inheriting the same NW_Logger. NW_Logger then needs only the changes of (a) for its own few AVR lines, and no board library carries `#if`.

### 5.3 Effect on the acceptance tests

- Byte-identical .hex (AVR). The test compares AVR .hex files before and after a change. Any of (a), (b), (c) can be checked with it unchanged: a refactor that adds an STM32 path must leave every AVR sketch's .hex identical, with one caveat. Replacing cli()/sei() with noInterrupts()/interrupts() on AVR is expected to produce the same instructions, because the AVR core defines them as those calls (~/.arduino15/packages/arduino/hardware/avr/1.8.6/cores/arduino/Arduino.h:101-102 `#define interrupts() sei()`, `#define noInterrupts() cli()`), and (b)'s inline wrappers are expected to inline away; both are exactly what the .hex comparison would confirm or refute. A change of `setAlarm`'s parameter type (2.3) changes AVR behavior and would change the .hex on purpose.
- An STM32 build needs its own baseline (.bin or .hex per sketch) and a statement of the pinned core version, because the STM32 core, its HAL and its toolchain are much larger inputs than arduino:avr. Whether two STM32 builds of the same tree are byte-identical was not tested.
- Host harness baselines. They record text output of pure functions compiled with the host g++ against stubs (run_library.sh). They do not depend on the target, so they do not change. As noted in section 2, they already reflect 32-bit int and 8-byte double. They would not have caught 2.1 as an AVR-versus-ARM difference, because the harness has only ever run one data model; the Libelle harness baseline shows whatever the 32-bit path gives. Whether that baseline exercises a negative acceleration through getG() was not checked.
- NW-Sim. It runs AVR firmware in simavr. An STM32 logger image cannot run there. The shared NW_Logger logic stays covered through the AVR Margay build; the STM32 seams (sleep, wake, storage, pin mapping) have no simulated test.

### 5.4 An STM32 column in NW-Tests/compile.py

What the file does now: one FQBN from the environment (compile.py:23), every sketch in sketches/ compiled once (:54-61), results keyed by sketch directory name `<Sensor>_<Logger>` (:63-64), flash and RAM parsed from two output lines (:43-44). An STM32 column would involve: (1) a list of (FQBN, which loggers it applies to) in place of the single FQBN, since a Margay sketch should not be compiled for the STM32 board; (2) a third dimension in results.json and results.md, which under the one-value-per-cell rule means a column group per architecture; (3) FQBN options, because STM32duino boards carry menu options in the FQBN (board part number, USB support, U(S)ART support, C runtime) and each combination is a different build; (4) confirming that the size regexes match STM32 output, which arduino-cli prints from the platform's size recipe (needs a trial compile); (5) the STM32LowPower and STM32RTC libraries added to the library list if used; (6) the custom variant installed where arduino-cli finds it, which conflicts with the script's deliberate empty sketchbook (:40) unless the platform is installed as a package; (7) CI installing the STM32 platform, whose download size was not checked; (8) the expected counts in NW-Tests/CLAUDE.md ("16 of 18") restated per architecture.

### 5.5 Estimated size of the port

These are estimates from counting code lines in the functions that touch the AVR (the counting commands are in the appendix), not measurements of a port.

| Library | Lines changed or added (estimate) | What the estimate rests on |
|---|---|---|
| NW_Core | 0 to 10 | EEPROM calls compile as they are; only if storage is abstracted do NW_Pages.h:32-33 change |
| NW_Logger | 40 to 80 | 3 includes, cbi macro (3 lines), PCINT ISR (3 code lines), 3 PCINT register lines, 2 register members, `keep_SPCR` line, 12 code lines in the two counter functions, the pull-up line, library.properties, plus guards or a small hardware header |
| Okapi_Library | 80 to 130 | powerAuto 23 code lines and powerAux 8, rewritten; sleepNow 15; turnOffSDcard 19 and turnOnSDcard 8, partly rewritten; about 20 pin initializers in Okapi.h:200-234 and Okapi.cpp:15-21; EXTERNAL/INTERNAL macros; a second serial object for the backhaul |
| Margay_Library (later) | 50 to 80 | 3 ADCSRA lines; sleepNow 14 code lines; turnOffSDcard 16 and turnOnSDcard 9; 4 raw pin numbers; the pin tables for three models in the constructor |
| DS3231_Logger | 2 to 6 | The header's snprintf_P branch; the setAlarm parameter type if 2.3 is to be made the same on both |
| Sensor libraries | 5 to 20 | Libelle.cpp:71-73 (the sign fix); Liasis.h:29-32 macro names and their uses |
| Board variant and platform (new) | several hundred, mostly generated | variant .h and .cpp, PeripheralPins.c, ldscript.ld, boards.txt entry; the core's generic L476R variant header alone has 228 lines (wc -l) |
| NW-Tests | 40 to 80 | compile.py's loop, results layout and CI workflow, per 5.4 |
| NW-Provision and NW-Build | not estimated | A new programmer back end and a storage-address model; outside this study's reading |

For Okapi alone, the library changes sum to roughly 130 to 250 lines across NW_Logger, Okapi_Library, DS3231_Logger and two sensor libraries, against 6223 lines in the five core libraries' src/ directories (1583 + 2309 + 1026 + 924 + 381; 5299 without Margay's 924). The count excludes the variant, the tooling and any behavior work that a trial on hardware would add (sleep current, USB, the LED PWM).

## 6. Gains, and losses or risks, in firmware terms

Gains (facts):

| Item | ATmega1284P as configured | STM32L476 as the core defines it | Evidence |
|---|---|---|---|
| Flash | 130048 bytes available | 262144 to 1048576 bytes by part | boards.txt:95; boards_entry.txt:8, 35, 53 |
| RAM | 16384 bytes | 131072 bytes | boards.txt:96; boards_entry.txt:9 |
| Current sketch size | 57574 to 68098 bytes of flash and 2956 to 3491 bytes of RAM for Okapi sketches | Not known | NW-Tests/results.md; the ARM size needs a trial compile |
| U(S)ARTs | 2 (UNVERIFIED, from the part's datasheet figures) | USART1, USART2, USART3, UART4, UART5, LPUART1 | PeripheralPins.c PinMap_UART_TX of the L476R variant |
| I2C buses | 1 | I2C1, I2C2, I2C3 | Same file, PinMap_I2C_SDA |
| SPI buses | 1 (plus USART-as-SPI) | SPI1, SPI2, SPI3 | Same file, PinMap_SPI_MOSI |
| Clock | 8 MHz | Generic variant runs MSI with PLL (PLLN 40, PLLR 2); 80 MHz if MSI range 6 is 4 MHz (UNVERIFIED) | boards.txt:109; generic_clock.c:32-42 |
| Floating point | Software, 4-byte only | Hardware single precision; 8-byte double in software | boards.txt:13613 |
| ADC | 10-bit | 12-bit or more native (12 is the floor the core assumes), reported as 10-bit by default; internal VREFINT, temperature and VBAT channels | wiring_analog.c:51-63 and pins_arduino.h:288-290; docs/API.md "ADC internal channels" |
| Wire buffer | 32 bytes fixed | 32 minimum, grows | Wire.h:45; Wire.cpp:431-455 |
| Flash strings | Need F() and PROGMEM to stay out of RAM | const data stays in flash without them | pgmspace shim |
| MCU watchdog | None on Okapi (external timer serves the radio) | IWDG available in the part | Okapi.cpp:26-37; IWatchdog.h |
| Second clock | None | Internal RTC with two alarms | STM32RTC README |
| Debug | Serial prints | SWD with breakpoints (OpenOCD and ST-Link entries in boards.txt) | boards.txt:14497-14525 |
| Atomic access | 16-bit and 32-bit variables need guards against ISRs | 32-bit loads and stores are single instructions | NW_Logger.cpp:1085-1095 comment |

Losses and risks (each is a fact about what was read, not a forecast):

1. NW-Sim cannot run the STM32 firmware (simavr is an AVR simulator). The recorded logger cases, the sleep conformance checks and the in-the-loop sensor tests have no STM32 counterpart.
2. NW-Provision writes identity with avrdude to an AVR EEPROM (avrdude.py:37-54); NW-Build's EESAVE logic is AVR fuse logic. Neither applies. Page 0 on STM32 would live in the last flash page, with no fuse that protects it from a full-chip erase.
3. EEPROM emulation costs a full page of RAM (2 kB on L4, 8 kB on U5), erases the whole page on every single-byte write, and has no wear leveling (4.1). The logger only reads it, so the write cost matters for provisioning and for any future firmware that stores state.
4. Users must install STM32CubeProgrammer themselves (4.7), and the serial and DFU routes need the Boot pin, where the AVR board uploads through a serial bootloader with avrdude bundled by the IDE.
5. The USB device code in the core is under SLA0044, which the core's own License.md says is not open source and must not be subjected to open-source terms (4.9). The Northern Widget libraries are GPL-3.0. Whether a GPL-3.0 firmware image may include that USB code is a legal question this study does not answer. Builds with "USB support: None" do not include it (inference from the menu's `-DUSBD_USE_CDC` flag; not verified in a build).
6. USB CDC as `Serial` interacts with deepSleep (issue 114) and cannot also be the Feather backhaul (1.8).
7. Logged text can change in the last digit of float columns (2.4, 2.5, 2.6), so an STM32 Okapi and an AVR Margay reading the same sensor may print values that differ by one count in the last place. The discover-versus-programmed byte-for-byte comparison in NW-Tests is within one build and is not affected.
8. Five silent behavior changes need a decision or a fix before any STM32 logger is trusted: 2.1 (Libelle sign), 2.2 (counter pull-up), 2.3 (alarm interval width), 2.9 (EXTERNAL), 2.11 (LED PWM).
9. The core changed its API layer at 3.0.0 in July 2026, and the low-power and RTC libraries followed with versions that require it. A port would pin core and library versions, and upgrades become a maintained task. The AVR core has been stable by comparison (not measured here).
10. Standby and Shutdown wake by reset. The logger keeps its file number, kept interval, counters and message set in RAM across sleep (NW_Logger.h:540-559), so only Stop mode fits the present structure. Using the deeper modes would be a restructuring, not a port.
11. Two architectures mean two compile matrices, two sets of expected sizes, and house rules (byte-identical .hex, style checks, the clang-format file) applied to a second toolchain.
12. `double` arithmetic is software on these parts and 8 bytes wide; code written with double literals (section 2.6) pulls in the double-precision library. The effect on size and speed is unknown without a compile.
13. Identifier collisions with the HAL and CMSIS headers are possible (2.16 and the list in section 7).

## 7. Questions that need a trial compile

1. Does the stack compile at all after the three AVR includes are guarded, and what is the first error list? (Expected errors, from reading: ISR/PCINT names, PCMSK/PCIFR/PCICR, SPCR, ADCSRA, DDRC/PORTC/PINC, set_sleep_mode and its family, power_spi_*, cli/sei.)
2. DS3231_Logger.h:23: is the snprintf_P redefinition a warning or an error under the platform's flags?
3. DS3231_Logger.cpp:233: is the narrowing initializer accepted by arm-none-eabi-g++ at gnu++17 without -fpermissive and without -Wno-error=narrowing?
4. Okapi.h:27-28 (`INTERNAL`, `EXTERNAL`), Liasis.h:29-32 (`ADC0`-`ADC3`), DS3231_Logger.h:27-32 (`SECOND`-`YEAR`), NW_Logger.h:41-52 (`RED`, `GREEN`, `BLUE`, `ON`, `OFF`), members named `TX`, `RX`, `PG`, `D0`-`D3`, `C0`, `C1`: which collide with core, HAL or CMSIS macros?
5. `digitalWrite(pin, bool)` and `pinMode(pin, uint8_t)` call sites: do all resolve through Compat.h's int overloads without ambiguity?
6. NW_Readings.h:105-106: which sqrt overload is chosen?
7. strlcpy (NW_Logger.cpp:263) and the other libc calls: all present in newlib nano?
8. Binary constants B00000010 (DS3231_Logger.cpp): deprecated-enum warnings only?
9. Flash and RAM of an Okapi sketch on an L4 and a U5 target, with and without USB CDC, and with the EEPROM library linked.
10. Do compile.py's regexes ("Sketch uses N bytes", "Global variables use N bytes") match the STM32 platform's output?
11. Are two STM32 builds of the same tree byte-identical?
12. Do the AVR .hex files stay byte-identical when cli/sei become noInterrupts/interrupts and when the AVR-only lines are guarded?
13. Does SdFat select SdSpiSTM32Core.cpp's driver automatically (SD_HAS_CUSTOM_SPI path) with the workspace's SdFatConfig.h?
14. Does Adafruit_ADS1015.h from the Adafruit_ADS1X15 2.5.0 directory compile for STM32? (Two generations of that library's files sit in one directory.)

Beyond a compile, on hardware only: sleep current in Stop 2 with the card, the bus switch and the LED pins in their sleep states; wake latency against the DS3231 alarm; whether an upload preserves the last flash page; LED appearance under 1 kHz PWM; SD cards at a true 8 MHz.

## 8. UNVERIFIED

- ATmega1284P has 2 USARTs, 1 hardware I2C and 1 SPI; 4096 bytes of EEPROM (the stub and NW-Provision's 0x0FC0 agree with 4096, but the datasheet was not read).
- The AVR SPI clock ceiling of F_CPU/2 (2.12) and the AVR analogWrite PWM frequencies (2.11).
- MSI range 6 is 4 MHz, hence 80 MHz for the generic L476 clock.
- IWDG maximum timeout in seconds (the formula is cited; LSI_VALUE and the reload width were not read), and whether the IWDG keeps counting in Stop mode.
- Flash endurance, page erase time and Stop 2 current of any L4 or U5 part (no datasheet was read).
- Whether STM32CubeProgrammer's sketch upload erases the last flash page.
- That an external programmer can write Page 0 directly into the emulation page (inferred from the memcpy in eeprom_buffer_fill()).
- That builds with USB support "None" contain no SLA0044 code.
- The licenses of STM32LowPower and STM32RTC.
- Download size of the STM32 platform and its toolchain.
- STM32 support of the Adafruit libraries and MCP4725 beyond "no architecture-specific code found".
- The STM32U5 specifics other than page size, CPU and FPU flags: no U5 variant file was opened.

## 9. Not checked

- No compile, no hardware, no simulation.
- TCA9534 (in compile.py's library list), NW-Sim's sources, the firmware sketches in Project-Okapi and Deployments, and the Okapi schematic.
- The sensor libraries were scanned by regex and read only where the scan pointed; a line-by-line audit for width assumptions was not done. TP-Downhole and MaxBotix were read least.
- The STM32 reference manuals, datasheets and ST application notes (AN2606 was cited by the core's docs, not read).
- STM32LowPower's behavior with SPI and I2C peripherals across Stop (whether Wire and SPI need re-begin).
- The core's FAQ.md and Getting-Started.md beyond a grep.
- Alternatives to the bundled EEPROM emulation (for example a wear-leveled library or an external I2C EEPROM) were not surveyed.

## 10. Assessment

This section is judgment; everything above is what was read.

- The code that must change is concentrated and already mostly behind hooks. NW_Core is close to untouched, NW_Logger has about twenty architecture-bound lines, and the bulk is in Okapi's rail switching, sleep and SD power functions, which are board code that a new board revision would rewrite in any case.
- The compile errors are the easy part because the compiler lists them. The findings that carry risk are the ones in section 2 that compile cleanly: the Libelle sign extension, the pull-up idiom, the alarm width, the float text, and the EXTERNAL and cbi macros. Each is small; each would produce plausible wrong data or a quiet behavior change rather than a failure.
- The larger costs sit outside the libraries: provisioning (identity storage and NW-Provision), the upload workflow for users, the loss of NW-Sim coverage for the STM32 image, a second compile matrix, and tracking a core that restructured itself four months ago.
- The harness baselines being 32-bit, 8-byte-double already is a small point in the port's favor and also a caution: the host harness has never been a check on AVR-specific arithmetic, and it would not be a check on ARM-specific arithmetic either where char signedness matters.
- Of the three maintenance shapes in 5.2, (c) keeps `#if` out of board code and matches how NW_Logger was extracted, at the price of a second board library; (a) is the fewest lines; (b) only earns its keep if more than one board per architecture is expected. That choice belongs to the owner and depends on whether an AVR Okapi continues to exist.
- The SLA0044 term and the EEPROM-emulation design are the two items most likely to change the shape of a port rather than its size, and both can be settled by reading (a license reading; a provisioning design) before any compile.


---

# Appendix: working notes, in the order made

These are the raw notes appended during the reading. Where a note and the report above differ, the report is the later statement.


### Okapi_Library (HEAD 9b4df75) first-pass notes
- Okapi.cpp:528-553 powerAuto(): DDRC, PORTC, PINC direct access (PC2, PC3 outputs; PC7 input read with `PINC >> 7`). Timing comment at :534 says a 2 ms delay covers a measured 1.4 ms rail rise.
- Okapi.cpp:555-563 powerAux(): DDRC, PORTC.
- Okapi.cpp:654-670 sleepNow(): ADCSRA, set_sleep_mode(SLEEP_MODE_PWR_DOWN), cbi(ADCSRA, ADEN), sleep_enable(), sleep_bod_disable(), sei(), sleep_cpu(), sleep_disable(), `ADCSRA = 135`, Serial.begin(38400) after wake.
- Okapi.cpp:676-726 turnOffSDcard(): Serial.end(), pinMode(8/9/16/17, INPUT) by raw pin number, `SPCR = 0`, power_spi_disable().
- Okapi.cpp:728-753 turnOnSDcard(): power_spi_enable(), `SPCR = keep_SPCR`, `_sd.begin(SD_CS, SD_SCK_MHZ(8))`.
- Okapi.cpp:81, 671: Serial at 38400 is both the debug console and the backhaul to the Feather (:466-476 prints rows to Serial between "START BACKHAUL" and "END BACKHAUL").
- Okapi.cpp:15-21 and Okapi.h:200-234: pin numbers are MightyCore-style ATmega1284P Arduino pin numbers held as uint8_t members (C0 = 18, C1 = 19, Sw_Bus_Prime = 23 ...), so powerAuto()'s port math and the pin members describe the same pins two ways.
- Okapi.cpp:26-37: the constructor comment states that the board has no MCU hardware watchdog (TPL5111 is the telemetry module's power timer); wdtSeconds = 0.
- Okapi.cpp:487 `Val > 4095 || Val < 0` on uint16_t: same on both architectures.
- Okapi.cpp:93 `snprintf(..., "%u", (unsigned)_model)`: correct on both (unsigned is 16 bits on AVR, 32 on ARM; the cast matches the format).
- Okapi.cpp:588-593 float to integer casts `(uint16_t)(int16_t)(x * 100.0)`: `100.0` is a double literal; on AVR double is 4 bytes so the multiply is single precision, on ARM it is done in 8-byte double and then truncated. Results can differ in the last count only where the float product sits on a rounding boundary.

### NW_Logger (HEAD 000ffce) first-pass notes
AVR-only (will not compile):
- NW_Logger.h:16-19 includes avr/pgmspace.h, avr/sleep.h, avr/wdt.h, avr/power.h. :20 EEPROM.h. :55-57 cbi() macro built on _SFR_BYTE and _BV. :566-567 `byte keep_SPCR; byte keep_ADCSRA;` members that hold AVR register images.
- NW_Logger.cpp:22 `ISR(PCINT0_vect)` (log button on Port A pin-change interrupt).
- NW_Logger.cpp:136-138 digitalPinToPCMSK, digitalPinToPCMSKbit, PCIFR, PCICR, digitalPinToPCICRbit.
- NW_Logger.cpp:301 `keep_SPCR = SPCR;`.
- NW_Logger.cpp:1096-1099, 1107-1109 cli()/sei() critical sections around the 16-bit counter.
- NW_Logger.cpp:42-54 EEPROM.length(), EEPROM.read(); Page 0 is at EEPROM.length() - 64 (:48).
Portable API but behavior to check:
- NW_Logger.cpp:131, 134, 155, 507, 1068 attachInterrupt(digitalPinToInterrupt(pin), fn, FALLING) and detachInterrupt() inside an ISR (:1068).
- NW_Logger.cpp:153-154 `pinMode(extIntPin, INPUT); digitalWrite(extIntPin, HIGH);` is the AVR idiom that enables the internal pull-up. SILENT DIFFERENCE: on a non-AVR core writing HIGH to an input does not enable a pull-up, so the tipping-bucket input would float unless changed to INPUT_PULLUP.
- NW_Logger.cpp:267 `randomSeed(analogRead(A7))`: needs an A7 in the variant; the seed's width changes with ADC resolution (harmless).
- NW_Logger.cpp:401-424 LED_Color(): analogWrite() on three pins, values 0-255, active-low. AVR analogWrite(pin, 0) and (pin, 255) are plain digital writes; on STM32 a pin with a timer channel stays in PWM, a pin without one gets a digital write thresholded at half scale. The comment at :414-421 records an int-overflow bug specific to 16-bit int; the code now casts to uint32_t and is width-safe.
- NW_Logger.cpp:748 delayMicroseconds(5) pulse on WDHold.
- NW_Logger.cpp:36 `min(numVals, (uint8_t)sizeof(_i2cAdr))`: both operands uint8_t; matters if the core's min() is a template (needs a trial compile).
- NW_Logger.cpp:263 strlcpy(): present in avr-libc; newlib also has it (UNVERIFIED for the STM32duino toolchain; needs a trial compile).
- NW_Logger.cpp:807 `Wire.requestFrom(address, (uint8_t)32)`: a 32-byte read, exactly the AVR Wire buffer size.
- NW_Logger.cpp:83-114 serialTimeSet(): waits 100 ms and reads a time stamp from Serial at boot; with a USB CDC Serial the host port does not exist until enumeration finishes.
- NW_Logger.cpp:465, 484, 540 millis() differences in uint32_t: rollover-safe on both architectures.
- NW_Logger.cpp:1085-1100 comment says the cli/sei guard exists because a 16-bit read is two instructions on an 8-bit AVR. On a 32-bit ARM the 16-bit read is atomic but read-then-reset is still two steps, so a guard is still needed for `reset0`.
- NW_Logger.h:542 `volatile int _awakeCount` incremented in run() and zeroed in the ISR path: width-independent.
- Structure: run() calls the virtual sleepNow() (:522) and continues after it returns, with all state (file number, interval kept, counters, message set) in RAM. That structure fits a RAM-retaining stop mode. It does not fit standby or shutdown modes, where wake is a reset.

### NW_Message.h notes
- :82-101 twenty `static const char ...[] PROGMEM` strings; :111 a PROGMEM table of struct { uint8_t band; const char* word; }; :137 pgm_read_byte; :272 pgm_read_ptr; :270-272 __FlashStringHelper casts. All portable if the core's avr/pgmspace.h shim defines PROGMEM, pgm_read_byte, pgm_read_ptr and the core has __FlashStringHelper and F(). The struct is read member by member, so the 2-byte (AVR) versus 4-byte, padded (ARM) pointer layout does not matter.

### Margay_Library (HEAD 63bbec9) first-pass notes
AVR-only:
- Margay.cpp:191 `ADCSRA = 0b10000111;` :357 same; :577-587 sleepNow(): keep_ADCSRA = ADCSRA, set_sleep_mode, cbi(ADCSRA, ADEN), sleep_enable, sleep_bod_disable, sei, sleep_cpu, sleep_disable, `ADCSRA = 135`.
- Margay.cpp:606-607 `SPCR = 0; power_spi_disable();` :615-616 `power_spi_enable(); SPCR = keep_SPCR;`.
- Margay.cpp:596-599 pinMode(16/17/8/9, INPUT) by raw ATmega1284P pin numbers (SCL, SDA, RX0, TX0 per the comment at :592).
Silent differences:
- Margay.cpp:361, 365, 371 analogRead() scaled by 1023 (10-bit) against a fixed 3.3 V; BatSense_Pin and VRef_Pin are small integers (2, 3, 0) passed to analogRead() as analog channel numbers, not as Ax names.
- Margay.cpp:365 `comp` is computed and never used (not an architecture matter; recorded because it reads VRef_Pin).
- Margay.cpp:371, 393, 207-208, 506-513: float expressions with double literals (`1023.`, `100.0`, `1000.0`, pow(x, 2)). AVR evaluates them in 4-byte arithmetic; ARM evaluates them in 8-byte double and rounds once at the end. Values can differ in the last bit of the float.
- Margay.cpp:423-425 `out.print(float)`: the logged text is produced by the core's Print::printFloat, which is a different implementation on each core (see the Print comparison below).

### DS3231_Logger (HEAD 4179b06) notes
- DS3231_Logger.h:20-24 `#ifdef __AVR__ #include <avr/pgmspace.h> #else #define snprintf_P snprintf #endif`. On STM32 the #else branch is taken. If the core's own pgmspace shim (pulled in by Arduino.h at :19) already defines snprintf_P, this is a macro redefinition (warning or error: needs a trial compile).
- DS3231_Logger.cpp:115-146 snprintf_P with PSTR(): needs PSTR from the core.
- DS3231_Logger.cpp:45-47, 76-94, 278-280 B00000010-style binary constants (Arduino binary.h).
- SILENT DIFFERENCE, DS3231_Logger.cpp:195 `int setAlarm(unsigned int Seconds)`: NW_Logger passes `_logInterval`, an unsigned long (NW_Logger.cpp:462, 470, 489, 512; NW_Logger.h:552). On AVR unsigned int is 16 bits, so an interval above 65535 s is truncated modulo 65536 (86400 becomes 20864). On ARM unsigned int is 32 bits and the full value arrives, so the :233 day term `(Seconds - Seconds % 86400) / 86400` can become nonzero for the first time. The two architectures arm different alarms for a 24-hour interval.
- DS3231_Logger.cpp:233 `int AlarmVal[7] = { Seconds % 60, ... }` is a narrowing conversion (unsigned int to int) inside braces. avr-gcc under the Arduino AVR platform compiles it; the host harness (g++, 32-bit int) also compiles it (extras/test/run.sh exists). Whether arm-none-eabi-g++ with STM32duino's flags makes it a warning or an error needs a trial compile.
- DS3231_Logger.cpp:66, 177 `Wire.requestFrom(ADR, 7)` with int arguments: needs the (int, int) overload.
- DS3231_Logger.cpp:183-184 quarter-degree arithmetic with double literals: exact in both widths, so no difference.
- NW_Schedule.h: every quantity is uint32_t; no width dependence found. NW_TimeStamp.h:45-55 compares char against '0'..'9' and whitespace only; char signedness does not matter there.

### NW_Core notes
- NW_Pages.h:9 `#include <EEPROM.h>`; :32-33 loadStored(int base) reads 64 bytes with EEPROM.read(). Every library that includes NW_Core.h therefore includes EEPROM.h. These are the EEPROM hits the earlier grep counted.
- NW_Device.h:32 `#define NW_WIRE_CHUNK 32  ///< the AVR Wire buffer`; NW_Device.cpp:73-87 splits reads into 32-byte transactions. Correct on any core whose Wire receive buffer is at least 32 bytes.
- NW_Pages.h:98, :64; NW_Device.cpp:167, 203: `page[at] | (page[at + 1] << 8)` returned as uint16_t. Same value on both widths.
- NW_Pages.h:100-104 getFloat() memcpy of 4 bytes into a float: both targets are little-endian IEEE-754 single.
- NW_Readings.h:96-106 statistics in float with `sqrt(...)`. On AVR double is float. On ARM, if `sqrt` resolves to the double function, `sd / sqrt((float)_count)` at :106 is divided in double and rounded once, which can differ from the AVR result in the last bit of the float (needs a trial compile to see which overload is taken; the difference would show only if the printed digits reach that bit).
- NW_Device.cpp:8-12, 184-185 millis() differences in unsigned long: rollover-safe.
- NW_Report.h, NW_PlainSensor.h, NW_Device.cpp use F() in about 50 places; all through Print::print(const __FlashStringHelper*).

### Test infrastructure, as read
- compile.py:23 one FQBN, default NorthernWidget:avr:NW1284p, overridable by the FQBN environment variable. :43-44 parses "Sketch uses N bytes" and "Global variables use N bytes". :63-75 results.md has one column per logger name taken from the sketch directory suffix, with no architecture dimension. :26-28 the LIBRARIES list; :30 Adafruit libraries come from ~/Arduino/libraries/Adafruit_*.
- NW-Tests/results.md (2026-11-11): 22 sketches; Okapi sketches use 57574 to 68098 bytes of flash and 2956 to 3491 bytes of RAM; the largest Margay sketch (AllSensors) uses 82260 / 4650. (ATmega1284P: 16 kB SRAM and 128 kB flash, UNVERIFIED here, from the part's datasheet figures.)
- Host harness (NW_Core/extras/test/run_library.sh): `g++ -std=c++17 -Wall -Werror=format` on the host, stub Arduino.h/Wire.h/EEPROM.h, output diffed against baseline.txt. Eleven run.sh files exist (Apis, DS3231_Logger, Haar, Libelle, MCP23018, MS5803, NW_Core, NW_Logger, NW_Thermistor, T9602, Walrus). The host is a 64-bit machine with 32-bit int and 8-byte double, and the stub's Print::print(double) (Arduino.h:429-451) copies the AVR core's printFloat algorithm but runs it in 8-byte double. The baselines therefore already record 32-bit-int, 8-byte-double behavior, which is the STM32 data model and not the AVR one, except for char signedness (signed on x86-64, unsigned on ARM EABI).
- NW_Logger's harness covers only NW_TimeStamp.h (its run.sh says "The rest of the logger needs a card, a clock and a board, and lives in NW-Sim's transcripts instead").
- NW-Sim (NW-Sim/CLAUDE.md:3) runs "a Northern Widget logger's real firmware on a simulated board: simavr plus the parts". simavr simulates AVR cores only, so an STM32 build of the logger firmware cannot run in NW-Sim.
- The stub EEPROM.h has length() 4096, the ATmega1284P value.

### Sensor and part libraries: they run on the logger MCU
The sensors' firmware stays on AVR, but each sensor's Arduino library is compiled into the logger sketch, so on an STM32 Okapi all of them compile for ARM. The earlier grep found no AVR constructs in them. Silent differences found by scan:
- CONFIRMED BY READING, Libelle_Library/src/Libelle.cpp:71-73: `int LSB = Wire.read(); int MSB = Wire.read(); float g = ((MSB << 8) | LSB) * (0.0039);`. With a 16-bit int a high byte of 0x80 or more makes the value negative, which is how the ADXL343's signed 16-bit reading becomes a negative acceleration on AVR. With a 32-bit int the same bytes give 32768 to 65535, so every negative acceleration reads as a large positive one. This compiles without a warning.
- Checked and found equal on both widths: MCP3421.cpp:93-101 (the explicit sign extension at :100-101 gives the same long either way), Liasis.cpp:98-106 with :83-88 (the int is converted to unsigned int before use), Tally_I2C.cpp:143-147 (unsigned), MS5803.cpp:72 (uint16_t), Apis.cpp:199, 206 (assigned to int16_t), Walrus_I2C.cpp:113-124 and Haar.cpp:87-95 (explicit int16_t and uint32_t casts), Libelle.cpp:197-201 (explicit widths).
- Float arithmetic with double literals appears throughout (T9602.cpp:98-100, Liasis.cpp:38-71, Libelle.cpp:73, 81-82, MCP3421.cpp:118). Single operations with exactly representable constants give identical floats; chains of two or more operations (T9602.cpp:100 `... / 16384.0) * 165.0 - 40.0`) can differ in the last bit because ARM carries the intermediate in 8-byte double.
- NW_BME280.cpp:54-58 and Apis.cpp:695-697 use dtostrf(); Liasis, Tally, MaxBotix and TP-Downhole build rows with String(float). Both go through the core's own float-to-text code.
- MaxBotix_Library/src/Maxbotix.cpp:56, 94, 127 uses Serial1 (and does not compile today: NW-Tests/results.md).
- Possible macro collisions with the STM32 device headers (needs a trial compile): Liasis.h:29-32 `#define ADC0..ADC3` (CMSIS defines ADC1, ADC2 as peripheral pointers); Okapi.h:27-28 `#define INTERNAL 0`, `#define EXTERNAL 1`; DS3231_Logger.h:27-32 `#define SECOND..YEAR`; NW_Logger.h:41-52 `RED, GREEN, BLUE, ON, OFF`; member names TX, RX, PG, D0-D3, C0, C1 in Okapi.h:200-222 and Margay.h.

### Third-party dependencies as found in the workspace (web evidence added later)
- Include census of the five logger-stack libraries (`grep -rhE '^\s*#include' ... | sort | uniq -c`): Arduino.h, Wire.h, SPI.h, EEPROM.h, avr/pgmspace.h, avr/sleep.h, avr/wdt.h, avr/power.h, SdFat.h, DS3231_Logger.h, NW_BME280.h (which includes Adafruit_BME280.h), Adafruit_ADS1015.h, MCP4725.h, MCP23018.h, MCP3421.h, math.h, stdint.h, stddef.h.
- SdFat: workspace copy is greiman/SdFat 2.2.2 (library.properties `architectures=*`, HEAD 57900b2 dated 2023-04-05, clean tree). It carries a driver written for this core: src/SpiDriver/SdSpiSTM32Core.cpp:25-27 "Driver for: https://github.com/stm32duino/Arduino_Core_STM32", compiled when `STM32_CORE_VERSION` is defined; SdFatConfig.h:428-434 sets SD_HAS_CUSTOM_SPI for STM32_CORE_VERSION. SDFAT_FILE_TYPE is 3 on both targets (SdFatConfig.h:72-79: type 1 only for AVR below 32 kB). DESTRUCTOR_CLOSES_FILE is 0 (SdFatConfig.h:335-336).
- Adafruit_ADS1X15 2.5.0, Adafruit_BME280_Library 2.3.0, Adafruit_BusIO 1.17.4, Adafruit_Unified_Sensor 1.1.15 (copies in ~/Arduino/libraries): all `architectures=*`. Adafruit_BusIO has an explicit STM32 branch (Adafruit_SPIDevice.cpp:157 `#elif defined(STM32)`); its I2C path has no STM32-specific code and falls through to the generic Wire calls. The Adafruit_ADS1X15 directory holds both Adafruit_ADS1015.h and Adafruit_ADS1X15.h; Okapi.h:8 includes the former.
- MCP4725 (NorthernWidget-Skunkworks fork, flat layout): includes only Arduino.h and Wire.h (MCP4725.h:21-26); no AVR conditionals found.
- MCP23018: includes only Arduino.h (MCP23018.h:20); `architectures=*`.
- DS3231_Logger, MCP3421, NW_BME280: `architectures=*`. NW_Logger declares `architectures=avr` (library.properties), which Arduino tooling reports as a warning for other architectures.

### STM32duino core, as read from source at release 3.1.0 (web)
Version facts (`gh api repos/stm32duino/Arduino_Core_STM32/releases`): 3.1.0 published 2026-11-12; 3.0.0 2026-07-23; 2.12.0 2025-12-16; 2.11.0 2025-07-28; 2.10.1 2025-03-14; 2.9.0 2024-11-22; 2.8.0 2024-06-27; 2.7.0 2023-11-16; 2.6.0 2023-07-05; 2.5.0 2023-03-30. That is two to three feature releases a year. At 3.x the core takes its Arduino API from a git submodule (.gitmodules: cores/arduino/api -> stm32duino/ArduinoCore-API), which is a structural change from 2.x: Print, String, pgmspace and the pin functions are the ArduinoCore-API ones.
- Compile flags (platform.txt:74, 99, 102): -std=gnu++17, -fno-rtti, -fno-exceptions, -Os default (:155), newlib nano (:157 `--specs=nano.specs`). No -fpermissive (the Arduino AVR platform passes -fpermissive; UNVERIFIED here, from memory of that platform.txt).
- AVR header shims: the include path has "{api_dir}/deprecated-avr-comp" (platform.txt:42), so `#include <avr/pgmspace.h>` and `<avr/interrupt.h>` resolve. There is no avr/sleep.h, avr/wdt.h or avr/power.h in the 3.1.0 tree (tree listing), so NW_Logger.h:17-19 and Margay.h:17-19 stop the compile at the include.
- pgmspace shim (ArduinoCore-API deprecated-avr-comp/avr/pgmspace.h): :32 `#define PROGMEM` (empty), :36 `#define PSTR(str) (str)`, :102 `#define snprintf_P(s, f, ...) snprintf((s), (f), __VA_ARGS__)`, :109 pgm_read_byte, :113 `#define pgm_read_ptr(addr) (*(void *const *)(addr))`. String.h:44-45 declares __FlashStringHelper and F(). So NW_Message.h's table and every F() compile as plain const data in flash; nothing is copied to RAM because const data stays in flash on ARM.
- DS3231_Logger.h:23 `#define snprintf_P snprintf` then redefines the shim's function-like macro at pgmspace.h:102 with a different body (String.h:31-33 includes the shim through Arduino.h first). Compilers report that as a redefinition diagnostic; whether it is fatal under this platform's flags needs a trial compile.
- avr/interrupt.h shim is an empty file; `grep -n 'sei\|cli()'` over wiring.h, Common.h and the shim finds nothing. cli() and sei() (NW_Logger.cpp:1096-1109; Margay.cpp:582; Okapi.cpp:659) are therefore undefined; the core offers interrupts()/noInterrupts() (wiring.h:88-90).
- wiring.h:97-99 defines `cbi(reg, bitmask) *reg &= ~bitmask` under `#ifndef cbi`, a different meaning from NW_Logger.h:55-57's AVR cbi(sfr, bit). Whichever header comes first wins.
- wiring.h:83-85 `#define DEFAULT 1` and `#define EXTERNAL 0`. Okapi.h:28 `#define EXTERNAL 1` redefines it with the opposite value.
- Pin API is typed (Common.h:118-120): pinMode(pin_size_t, PinMode), digitalWrite(pin_size_t, PinStatus), PinStatus digitalRead(pin_size_t). Compat.h adds int overloads for pinMode and digitalWrite, which is what `digitalWrite(I2C_SW, State)` with a bool (Okapi.cpp:566; Margay.cpp:543-550) would bind to. Needs a trial compile to confirm no ambiguity.
- min/max are two-type templates in C++ (Common.h:147-157), so NW_Logger.cpp:36 is fine.
- Binary.h:46-60 keeps B00000010-style constants as a deprecated enum (DS3231_Logger.cpp uses them): compiles, with deprecation warnings.
- digitalWrite does not touch the pull configuration (wiring_digital.c: digitalWrite() calls digitalWriteFast(); pulls are set only in pinMode() by the INPUT_PULLUP case). This confirms the silent difference at NW_Logger.cpp:153-154.
- pinMode() on a pin that analogWrite() configured stops the PWM first (wiring_digital.c, the is_pin_configured branch).
- analogRead: default resolution 10 bits (pins_arduino.h:288-290 `ADC_RESOLUTION 10`), mapped from the ADC's native resolution (wiring_analog.c:195-198). A small integer n below NUM_ANALOG_INPUTS is taken as analog input n (pins_arduino.h:150-151), the same convention Margay.cpp:361-365 relies on. So Margay's 1023 scaling keeps working by default. analogReference() exists (wiring_analog.c:175).
- analogWrite: default 8 bits (pins_arduino.h:296-298), default PWM frequency 1000 Hz (wiring.h:73 comment); a pin with a timer channel gets hardware PWM (wiring_analog.c:259-260); a pin with none is written LOW or HIGH after mapping to 8 bits (:267-271). The LED pins of a board variant need timer channels for LED_Color()'s dimming to behave as on AVR.
- attachInterrupt(pin_size_t, voidFuncPtr, PinStatus) through EXTI (WInterrupts.cpp); `digitalPinToInterrupt(p)` returns p itself when the pin is valid (pins_arduino.h:178). detachInterrupt() only disables the EXTI line, so calling it inside the ISR (NW_Logger.cpp:1068) is ordinary code.
- Print::printFloat (ArduinoCore-API Print.cpp:416) is the same algorithm, line for line, as the AVR core's (~/.arduino15/packages/NorthernWidget/hardware/avr/0.3.1/cores/MightyCore/Print.cpp:222): add 0.5/10^digits, print the integer part, then peel digits. The difference is the width of `double`: 4 bytes on AVR, 8 on ARM. A float that sits within float rounding error of a half-step in the last printed digit can therefore print one count differently in the last digit on the two architectures. The host stub (NW_Core/extras/test/Arduino.h:429-451) runs the same algorithm in 8-byte double, so the harness baselines match what the ARM build would print.
- dtostrf (cores/arduino/avr/dtostrf.c in the core): its own implementation (round by adding 0.5/10^prec, then sprintf of integer and fractional parts as %ld). avr-libc's dtostrf is a different implementation. NW_BME280.cpp:54-58 and Apis.cpp:695-697 go through it; last-digit agreement with AVR is not guaranteed.
- printf family: the default C library is "Newlib Nano (default)" without float printf (boards.txt:19430-19431 lists "Newlib Nano + Float Printf" as a separate option). The scan found no %f in the logger stack (formats seen: %d, %u, %s, %05d, %02d, %04d).
- Wire (libraries/Wire/src/Wire.h): :45 `#define BUFFER_LENGTH 32` is a minimum; buffers are heap-allocated with realloc and grow (Wire.cpp:431-455). requestFrom(uint8_t address, size_t len) returns size_t (Wire.h:286-293). write(int), write(unsigned int), write(unsigned long) inline overloads exist (:390-417). endTransmission(bool) for repeated start exists (:276), which Okapi.cpp:368, 396 use. So the 32-byte Page 0 read (NW_Logger.cpp:807) and NW_WIRE_CHUNK 32 hold. The buffers come from the heap, which the AVR Wire does not use.
- EEPROM (libraries/EEPROM): on parts without a true data EEPROM (L4 and U5 have none: UNVERIFIED against the reference manuals; L0 and L1 are the families with DATA_EEPROM_BASE) the "EEPROM" is the last page of program flash (stm32_eeprom.c: FLASH_BASE_ADDRESS = FLASH_END + 1 - FLASH_PAGE_SIZE) mirrored in a static RAM buffer of E2END + 1 = FLASH_PAGE_SIZE bytes (`static uint8_t eeprom_buffer[E2END + 1]`). eeprom_read_byte() copies the whole page into the buffer and returns one byte; eeprom_write_byte() changes one byte in the buffer, then erases the page and reprograms all of it (eeprom_buffer_flush()). There is no wear leveling: one EEPROM.write() is one erase cycle of that page. EEPROM.length() is E2END + 1, so NW_Logger.cpp:48's `EEPROM.length() - 64` lands at the top of that page. Buffered calls (eeprom_buffered_write_byte() then one eeprom_buffer_flush()) write many bytes for one erase. Because the stored form is a plain image of the page, an external programmer could write Page 0 and Page 1 directly at the last 64 bytes of flash (inference from the memcpy in eeprom_buffer_fill(); not tested).
- Watchdog (libraries/IWatchdog/src/IWatchdog.h): IWatchdog.begin(timeout_us, window_us) (:58), set() (:65), get() (:73), reload() (:78), isEnabled() (:83), isReset(bool clear) (:92), clearReset() (:96). Limits are computed from LSI_VALUE (:30-32): maximum (256 * 1000000 / LSI_VALUE) * IWDG_RLR_RL microseconds, about 32.8 s for a 32 kHz LSI and a 12-bit reload (arithmetic mine: 256e6/32000 * 4095 = 32.76e6; the reload width per family is UNVERIFIED).
- Serial selection (WSerial.h:22-26 and boards.txt:17823-17826): with the menu option "USB support: CDC (generic 'Serial' supersede U(S)ART)" `Serial` is `SerialUSB`; with "CDC (no generic 'Serial')" or "None" `Serial` is a hardware UART chosen by SERIAL_UART_INSTANCE in the variant (variant_generic.h:173). It is a build option, not a property of the code.
- Upload methods offered for generic L4 boards (boards.txt:14497-14525): STM32CubeProgrammer over SWD, J-Link, Serial (the ROM UART bootloader) or DFU (the ROM USB bootloader); Black Magic Probe; OpenOCD with ST-Link or DAPLink.
- A variant (variants/STM32L4xx/L475R(C-E-G)T_L476R(C-E-G)T_L486RGT/ as the example) is: variant_<BOARD>.h (pin macros, NUM_DIGITAL_PINS, NUM_ANALOG_INPUTS, default SPI/Wire/Serial pins, timers for tone and servo), variant_<BOARD>.cpp (the digitalPin[] and analogInputPin[] arrays and SystemClock_Config()), PeripheralPins.c, PinNamesVar.h, ldscript.ld, boards_entry.txt, plus a boards.txt entry. The digitalPin[] array fixes which MCU pin each Arduino pin number means, so a custom variant can keep the ATmega1284P board's numbers (Okapi.h:200-234) pointing at the equivalent functions. The generic L476 clock is MSI + PLL (generic_clock.c:32-49).
