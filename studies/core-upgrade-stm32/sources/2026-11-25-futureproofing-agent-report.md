STATUS: COMPLETE

# Future-proofing, risks, and alternatives for an STM32 core in Okapi

Agent report, 2026-11-25. Outside view only. Every number below was read from the named source on 2026-11-25 unless a date is given. The companion file `2026-11-25-futureproofing-sources-log.md` lists every source, failed pages included. "UNVERIFIED" means no source was read for the value. Facts come first in each part. Judgment is confined to the sections headed "Assessment".

Access limits that shaped the work: st.com and microchip.com product pages could not be fetched from this machine. ST datasheets, application notes and the longevity table were read from Wayback Machine captures with `pdftotext`. Digi-Key pages were read live.

## What the evidence supports, in brief

1. A low-power STM32 meets every stated requirement, and the STM32L4 meets them with the most margin. The newer STM32U5 does not reach the 2 to 3 uA stop-mode target in the package that shares the L4 footprint.
2. ST publishes one footprint across three families: LQFP-48 and LQFP-64 take an L4, a non-SMPS U5, or a non-SMPS U3 with one pin changed (PB11 becomes VCAP).
3. All three families were on ST's rolling 10-year list at "January 2035" (U3: "March 2035") in the latest capture of the table, dated 2025-09-11.
4. The Arduino core for STM32 is healthy and is carried by one ST employee. Arduino's own Zephyr-based core now supports an STM32U585 board, which is a second path.
5. Three things do not carry over from the AVR without work: sketch upload needs a separately installed ST program, EEPROM is flash emulation, and the core has no USB mass-storage class.
6. Supply is the weakest point. Digi-Key quotes a 52-week factory lead time on four of the five STM32 parts checked, against 21 weeks for the ATmega1284P, and a trade source reports renewed tightening and a 5 % ST price rise in 2026.
7. No alternative family beats the STM32L4 on the full requirement list. Renesas RA4M1 is the one that deserves a bench look. Keeping the ATmega1284P and replacing only the FTDI bridge is a real option that solves the single-source problem and none of the others.

## 1. STM32 family outlook

### 1.1 Launch dates and longevity

| Family | Core | Launched | Source for launch | "Available until" (table capture 2025-09-11) | Parts listed | Status in table |
|---|---|---|---|---|---|---|
| STM32L0 | Cortex-M0+ | 2014-02 | Wikipedia STM32 | January 2035 | 99 | Active |
| STM32L4 | Cortex-M4F | 2015 | Wikipedia STM32 | January 2035 | 94 | Active |
| STM32L4+ | Cortex-M4F | 2017-11 (infobox says 2016) | Wikipedia STM32 | January 2035 | 45 | Active |
| STM32G0 | Cortex-M0+ | 2018 | Wikipedia STM32 | January 2035 | 99 | Active |
| STM32G4 | Cortex-M4F | 2019 | Wikipedia STM32 | January 2035 | 83 | Active |
| STM32WB | Cortex-M4 + M0+ | 2018 announced, about 2019 sampling | ST blog (search summary) | January 2035 | 18 | Active |
| STM32WL | Cortex-M4 (+M0+) | 2020 | ST blog (search summary) | January 2035 | 17 | Active |
| STM32U5 | Cortex-M33F | 2021-02 | Wikipedia STM32 | January 2035 | 74 | Active |
| STM32WBA | Cortex-M33 | early 2023 | ST blog (search summary) | January 2035 (one part April 2035) | 33 | Active |
| STM32U0 | Cortex-M0+ | 2024-03-19 | ST press release P4616S | January 2035 | 26 | Active |
| STM32U3 | Cortex-M33F | 2025-03-04 | ST press release (GlobeNewswire) | March 2035 | 12 | Active |

Sources: longevity table, Wayback capture of 2025-09-11, http://web.archive.org/web/20250911110018/https://www.st.com/content/st_com_cx/en/about/quality-and-reliability/product-longevity/jcr:content.content.10_0.html (1,533 STM32 rows parsed). Launch dates: https://en.wikipedia.org/wiki/STM32 (secondary), https://newsroom.st.com/media-center/press-item.html/p4616.html, https://www.globenewswire.com/news-release/2025/03/04/3036607/0/en/STMicroelectronics-reveals-STM32U3-microcontrollers-extending-ultra-low-power-innovation-for-remote-smart-and-sustainable-applications.html.

How the program works (ST community article, 2025-12-19, https://community.st.com/t5/stm32-mcus/how-to-check-stm32-part-numbers-longevity/ta-p/863108): the commitment is 10 years and is renewed each year. The date shown is the renewal year plus 10. A part that leaves the program keeps its last date. By that rule the 2026 table should read January 2036. That table was not captured and st.com was unreachable. The 2026 dates are UNVERIFIED.

What leaving the program looks like, from the same table: the STM32L1 family is split. 62 parts are Active at January 2035. 25 parts are marked NRND and frozen at January 2032.

The escape clause, quoted from the program page (Wayback capture 2026-10-29, http://web.archive.org/web/20261029134247/https://www.st.com/content/st_com/en/about/quality-and-reliability/product-longevity.html): "In case of significant volume decrease, technology or manufacturing changes, a switch to a comparable product, another technology or a different manufacturing facility could be decided by STMicroelectronics who will notify customers using the standard STMicroelectronics product/process change policy (PCN)." The commitment "includes the period of notification" of the end-of-life policy.

### 1.2 Which families ST is extending

| Evidence | Date | Source |
|---|---|---|
| STM32U3 announced as the new ultra-low-power line, "near-threshold" design | 2025-03-04 | ST press release (GlobeNewswire URL above) |
| AN6051 (L4 to U3 migration) revised to Rev 2 and now covers U356/366, U375/385, U3B5/3C5 | 2026-02 | AN6051 Rev 2 |
| STM32 Summit 2026 announced STM32A (automotive), STM32G5 (Cortex-M33), STM32H7P. Coverage read mentions no U-series or L-series news | 2026-11-10 | https://www.electronicdesign.com/technologies/embedded/article/55417773/electronic-design-stm32-summit-2026-introduces-stm32a-stm32g5-stm32h7p-and-ai-tools |
| ST "unified platform": 40 nm flash, 18 nm FD-SOI with phase-change memory, TSMC eNVM | 2026-11-10 | same article |
| STM32duino added C5, H5E/F and U3 variants in 2025 to 2026. No new L4 parts since 2.11.0 (L412RB) | 2026-11-12 | release notes 3.1.0 and supported-boards table |
| Datasheet revision dates: L476 Rev 11 July 2024. L433 Rev 8 July 2024. U575 Rev 10 July 2024. U385 Rev 2 February 2025. L072 Rev 5 November 2019. WLE5 Rev 12 December 2022. G0B1 Rev 6 February 2026 | as listed | datasheets (Wayback) |

What ST says about the future of the L4 specifically: nothing found. UNVERIFIED.

### 1.3 Package and pin compatibility in LQFP-48 and LQFP-64

| From | To | Package variant | LQFP-48 | LQFP-64 | Difference | Source |
|---|---|---|---|---|---|---|
| STM32L4 | STM32U575/585 | without SMPS | Compatible | Compatible | PB11 becomes VCAP (pin 22 on LQFP-48, pin 30 on LQFP-64) | AN5372 Rev 2, Tables 4 and 5 |
| STM32L4 | STM32U575/585 | with SMPS ("Q") | New pinout | New pinout | Not compatible | AN5372 Rev 2 |
| STM32L4 | STM32U356/366, U375/385, U3B5/3C5 | without SMPS | Compatible | Compatible | PB11 becomes VCAP | AN6051 Rev 2, Table 3 |
| STM32L4 | STM32U3 | with SMPS ("Q") | New pinout | New pinout | Not compatible | AN6051 Rev 2 |
| STM32L4+ | any | n/a | Only L4P5/L4Q5 | Only L4P5/L4Q5 | L4R/L4S lines are not offered in 48 or 64 pins | AN5372 Table 4, AN6051 Table 3 |

AN5372: http://web.archive.org/web/20240320120823/https://www.st.com/resource/en/application_note/an5372-migrating-from-stm32l4-and-stm32l4--to-stm32u5-mcus-stmicroelectronics.pdf. AN6051: http://web.archive.org/web/20260809011045/https://www.st.com/resource/en/application_note/an6051-migrating-from-stm32l4-and-stm32l4-to-stm32u3-mcus-stmicroelectronics.pdf.

Register-level differences that the pin table hides (AN6051): "The SPI peripheral registers of STM32U3 are entirely incompatible with the STM32L4/STM32L4+ SPI registers." DMA is listed as "not compatible" in both notes. Pin compatibility of L0, G0, G4, U0, WL, WB with the L4 footprint was not checked. UNVERIFIED.

### 1.4 Stop-mode current

All values typical, from the datasheet named. Conditions are in the row.

| Part | Mode | Regulator | RAM retained | RTC | VDD | 25 C | 85 C | Source |
|---|---|---|---|---|---|---|---|---|
| STM32L476 | Stop 2 | LDO | 128 KB (all) | off | 3.0 V | 1.18 uA | 15.4 uA | DS10198 Rev 11, Table 45 |
| STM32L476 | Stop 2 | LDO | 128 KB (all) | LSE crystal | 3.0 V | 1.67 uA | 15.5 uA | DS10198 Rev 11, Table 45 |
| STM32L476 | Standby | n/a | none | off | not read | 120 nA | not read | DS10198 Rev 11, features |
| STM32L476 | Shutdown | n/a | none | off | not read | 30 nA | not read | DS10198 Rev 11, features |
| STM32L433 | Stop 2 | LDO | 64 KB (all) | off | not read | 1.0 uA | not read | DS11449 Rev 8, features |
| STM32L433 | Stop 2 | LDO | 64 KB (all) | on | not read | 1.28 uA | not read | DS11449 Rev 8, features |
| STM32U575 | Stop 2 | LDO | 8 KB | off | 3.0 V | 9.05 uA | 71.5 uA | DS13737 Rev 10, Table 55 |
| STM32U575 | Stop 3 | LDO | 8 KB | off | 3.0 V | 5.60 uA | 50.5 uA | DS13737 Rev 10, Table 61 |
| STM32U575 | Stop 3 | LDO | 8 KB | LSI | 3.0 V | 6.05 uA | 51.0 uA | DS13737 Rev 10, Table 61 |
| STM32U575 | Stop 2 | SMPS | 8 KB | off | 3.0 V | 3.90 uA | 31.5 uA | DS13737 Rev 10, Table 58 |
| STM32U575 | Stop 3 | SMPS | 8 KB | LSI | 3.0 V | 2.15 uA | 19.0 uA | DS13737 Rev 10, Table 64 |
| STM32U575 | Standby | n/a | none | off | not read | 210 nA | not read | DS13737 Rev 10, features |
| STM32U575 | Shutdown | n/a | none | off | not read | 160 nA | not read | DS13737 Rev 10, features |
| STM32U385 | Stop 3 | not read | 8 KB | not read | not read | 1.6 uA | not read | DS14830 Rev 2, features |
| STM32U385 | Stop 3 | not read | 256 KB (all) | not read | not read | 2.2 uA | not read | DS14830 Rev 2, features |
| STM32U385 | Stop 2 | not read | 256 KB (all) | not read | not read | 4.5 uA | not read | DS14830 Rev 2, features |
| STM32L072 | Stop | n/a | 20 KB (all) | on | not read | 0.86 uA | not read | DS10689 Rev 5, features |
| STM32WLE5 | Stop 2 | not read | not read | on | 3.0 V | 1.07 uA | not read | DS13105 Rev 12, features |
| STM32G0B1 | Stop 1 | n/a | n/a | n/a | n/a | not extracted | not extracted | DS13560 Rev 6 (no Stop 2 mode exists) |
| STM32U0 | any | n/a | n/a | n/a | n/a | UNVERIFIED | UNVERIFIED | datasheet capture unreadable |

The tables carry no -40 C column. Current falls with temperature in the columns that exist.

### 1.5 Other properties read from the datasheets

| Part | RAM | USART + UART | LPUART | USB | FPU | Supply | Temperature | 5 V-tolerant I/O |
|---|---|---|---|---|---|---|---|---|
| STM32L476 | 128 KB | 5 | 1 | OTG FS | yes | 1.71 to 3.6 V | -40 to 85/105/125 C | "most" |
| STM32L433 | 64 KB | 4 | 1 | FS device, crystal-less | yes | 1.71 to 3.6 V | -40 to 85/105/125 C | "most" |
| STM32U575 | 786 KB | not read | not read | OTG FS | yes | 1.71 to 3.6 V | -40 to 85/125 C | "most" |
| STM32U385 | 256 KB | 4 | 1 | FS | yes | 1.71 to 3.6 V | -40 to 105 C | "most" |
| STM32L072 | 20 KB | 5 | not read | FS, crystal-less | no | 1.65 to 3.6 V | -40 to 125 C | 78 of 84 |
| STM32WLE5 | 64 KB | 2 | 1 | none listed | no FPU stated | 1.8 to 3.6 V | -40 to 105 C | "most" |
| STM32G0B1 | 144 KB | 6 | 2 | FS, crystal-less | no | 1.7 to 3.6 V | -40 to 85/105/125 C | "multiple" |

### Assessment: family outlook

- The conservative choice for a ten-year product started in 2027 is the STM32L4. It is the only candidate that meets the 2 to 3 uA target in a stop mode with all RAM kept and the crystal RTC running (1.67 uA). It has the deepest Arduino coverage (87 generic board entries) and nine years of errata behind it. Its age is the cost. It launched in 2015, and nothing read shows ST investing in it beyond datasheet upkeep. The L1 rows show that ST does freeze older low-power parts while the family as a whole stays listed.
- The forward-looking choice is the STM32U3. It is ST's current ultra-low-power line, it is still gaining parts, and its headline stop current (1.6 to 2.2 uA) is in the L4 class. It has 12 parts on the longevity list, 9 Arduino board entries, and 345 pieces of the one LQFP-64 part at Digi-Key. The regulator condition behind its stop figures was not read. Check that before choosing a non-SMPS package.
- The STM32U5 is the weakest fit of the three for this instrument despite being the stated candidate. In the pin-compatible LDO package its stop current is 5.6 to 9 uA at 25 C. It reaches 2.15 uA only in the SMPS package, which has its own footprint and an inductor. Its strengths (786 KB RAM, TrustZone, 160 MHz) are not on the requirement list. Its one strategic advantage is that Arduino's current flagship board uses a U585.
- Because the logger is woken by an external DS3231, Standby or Shutdown with a wake-up pin is available on every family (30 to 210 nA). That removes the stop-current difference if the firmware can restart from reset on each wake, as an AVR logger that powers down between readings already does in effect. This is a firmware-architecture decision and it should be made before the family is chosen.
- The single-footprint property is the best hedge found in this study. Design the LQFP-64 land pattern with pin 30 routed to an optional capacitor, and the board accepts L4 today and U3 or U5 later. This only holds for non-SMPS parts.
- L0, U0 and G0 fail on the FPU. G0 also lacks Stop 2. WL fails on USB and UART count. WB and WBA add a radio the logger did not ask for. G4 is a mixed-signal family whose low-power figures were not checked.

## 2. Supply risk

### 2.1 What happened in 2021 to 2023

| Fact | Date | Source |
|---|---|---|
| Digi-Key quoted a 45-week manufacturer lead time on an STM32F103 | 2021-06 | ST forum (user report), https://community.st.com/t5/stm32-mcus-products/what-is-the-cause-of-stm32-shortage-when-will-stm32-processors/td-p/173026 |
| Digi-Key quoted 52 weeks and Mouser 53 weeks on an STM32 part | 2021-08 | same thread |
| Bitcraze reported a "600% price increase" on the STM32F072 and moved its product to the pin-compatible STM32L422 | 2021-04 | https://www.bitcraze.io/2021/04/global-semiconductor-shortage-and-price-updates/ |
| Forum thread titled "Now impossible to design with STM32 due to no stock and/or crazy..." | 2021-12-30 | https://community.st.com/t5/stm32-mcus-products/now-impossible-to-design-with-stm32-due-to-no-stock-and-or-crazy/m-p/76234 |
| Distributors "still saying 52 week lead times" on STM32F103 | 2022 | ST forum (search summary) |

No dated distributor price series for any STM32 was found. Peak broker prices and the recovery date are UNVERIFIED. The figures above are user and customer reports, not ST statements.

### 2.2 The picture in 2026

| Fact | Date | Source |
|---|---|---|
| STM32F103C8T6: "Every major authorized distributor now quotes 30 to 31 week lead times on new orders" | 2026-06-18 data | https://blog.findchips.com/mcu-mpu-shortage-watch-q2-2026/ |
| ST MCU price increase of 5 %, effective April 26 | 2026 | same |
| Supplyframe MCU/MPU price index 215.2 in Q2 2026, "more than twice the 2020 baseline" | 2026-05 data | same |
| ATSAMD21G18A-AU ships in 4 to 11 weeks. ESP32-S3 modules "abundant" | 2026-06-18 | same |
| China-made STM32 (Hua Hong, Wuxi, 40 nm) in volume production, delivered to customers in China | 2026-03 | https://www.trendforce.com/news/2026/03/23/news-stmicroelectronics-launches-locally-made-stm32-mcus-in-china-via-huahong-partnership/ (search summary) |

### 2.3 Digi-Key today (pages fetched 2026-11-25)

| Part | Package | In stock | Factory lead time | Price at 1 | Price at 100 | Status |
|---|---|---|---|---|---|---|
| STM32L433CCT6 | LQFP-48 | 4,838 | 52 weeks | $6.53 | $4.18 | Active |
| STM32L476RGT6 | LQFP-64 | 2,178 | 52 weeks | $13.12 | $8.73 | Active |
| STM32U575CIT6 | LQFP-48 | 4,123 | 30 weeks | $12.08 | $7.99 | Active |
| STM32U575RIT6 | LQFP-64 | not readable | 52 weeks | $11.81 | $7.84 | Active |
| STM32U385RGT6Q | LQFP-64 (SMPS) | 345 | 52 weeks | $8.52 | $5.54 | Active |
| ATMEGA1284P-AU | TQFP-44 | 8,279 | 21 weeks | $6.99 | $5.80 | Active |

URLs are in the sources log. "52 weeks" also appears on a Silicon Labs CP2102N. Whether Digi-Key uses 52 as a ceiling value was not determined.

### 2.4 Fabs, export, clones

| Topic | Finding | Verified? |
|---|---|---|
| ST manufacturing footprint | ST states 14 main sites in 9 countries: seven front-end fabs and seven back-end sites | Search summary of ST page. Page not opened |
| Front-end sites named | Crolles, Rousset, Tours (France). Agrate, Catania (Italy). Ang Mo Kio (Singapore) | Search summary |
| Which fab makes the L4, U5, U3 | Not found | UNVERIFIED |
| Back-end (assembly and test) site names and countries | Not found in any source read | UNVERIFIED |
| Second source for 40 nm STM32 | Hua Hong, Wuxi, under "China-for-China". Reported as serving customers in China | Search summary |
| US export classification of L4, U5, U3 | Not found. A forum comment says most ST MCUs are 3A991.a.2. Mouser lists a crypto-equipped F7 as 5A992.c | UNVERIFIED. Ask ST or read the distributor export data per part |
| Tariff exposure by destination | Not researched to a usable level | UNVERIFIED. Needs a customs broker |
| Pin-compatible clone of the L4, U5 or U3 | None identified | No candidate found. GD32 low-power lines not examined |
| GD32 as a general STM32 substitute | Reports say ADC, USB and clock subsystems differ. EEVblog thread: "GD32F303 is not a drop-in substitute for STM32F303". Olimex had to rebuild firmware for its GD32 board | Forum and vendor reports |

### Assessment: supply

- Supply is the strongest argument against the move. ST microcontrollers were the emblem of the 2021 shortage, the available evidence for 2026 shows a second tightening that includes ST by name, and the factory lead time quoted today is a year. The ATmega1284P is quoted at 21 weeks with 8,279 pieces in stock against 2,178 for the L476.
- The risk is manageable for a product at Northern Widget's volume, and the management is specific. (1) Use the common L4/U5/U3 footprint so that three families and several memory sizes can fill one board. (2) Buy the microcontrollers for a build before committing to the build. (3) Keep the design within what the Arduino core abstracts, so a family swap is a board-menu change.
- There is no credible clone path. Treat ST as a single source and plan with stock, not with second sources.
- The Hua Hong line widens ST's capacity and does not reduce geographic risk for a non-Chinese buyer.

## 3. Arduino ecosystem health

### 3.1 STM32duino (Arduino_Core_STM32)

| Measure | Value | Source (GitHub API, 2026-11-25) |
|---|---|---|
| Owner of every release since 2017 | fpistm (Frederic Pillon, profile company "STMicroelectronics") | /releases, /users/fpistm |
| Contributions by top four accounts | 3350, 156, 39, 28 | /contributors |
| Releases in the 24 months to 2026-11-25 | 6 (2.10.0, 2.10.1, 2.11.0, 2.12.0, 3.0.0, 3.1.0) | /releases |
| Latest release | 3.1.0, 2026-11-12 | /releases |
| Last push | 2026-11-24 | /repos |
| Open issues | 18 | search API |
| Open pull requests | 16 | search API |
| Issues opened, 2024-11-25 to 2025-11-24 | 77 | search API |
| Issues closed, same window | 74 | search API |
| Issues opened, 2025-11-25 to 2026-11-25 | 75 | search API |
| Issues closed, same window | 80 | search API |
| Stars | 3388 | /repos |
| Board rows in the supported-boards table | 1388 | docs/supported-boards/index.md |
| Generic STM32L4 rows | 87 | same |
| Generic STM32U5 rows | 16 | same |
| Generic STM32U3 rows | 9 | same |
| First-time contributors in release 3.1.0 | 7 | release notes |

Coverage detail. Generic L4 entries include LQFP-48 parts (L431C, L433C, L443C) and LQFP-64 parts (L431R, L433R, L452R, L462R, L475R, L476R, L486R). Generic U5 entries cover U575 and U585 in 48-pin, 144-pin and BGA packages, and the U59x/U5Ax lines in 144-pin. There is no generic entry for a 64-pin U575R or U585R, and none for U535 or U545. Pin-map folders for those parts exist in `variants/STM32U5xx`. Generic U3 entries are U375 and U385 in the SMPS 64-pin package and 100-ball packages. A custom board definition would be needed for a non-SMPS U3 or a 64-pin U5.

### 3.2 Libraries and known pain points

| Item | Finding | Source |
|---|---|---|
| Low power | STM32LowPower 2.0.0 (2026-07-24). Modes idle, sleep, deepSleep, shutdown. Wake on pin, RTC alarm, UART. I2C wake "Currently not available". Version 2.x requires core 3.x | https://github.com/stm32duino/STM32LowPower README |
| Which stop mode deepSleep uses | Not stated in the README | UNVERIFIED. Read the library source |
| RTC | STM32RTC, pushed 2026-11-11, 0 open issues | GitHub API |
| SD card | STM32SD (SDMMC with FatFs), pushed 2026-11-20, 0 open issues | GitHub API |
| Upload | Three of four methods (SWD, serial, DFU) call STM32CubeProgrammer. "STM32CubeProgrammer have to be installed manually as it is not provided through the tools packages." Documented failure cases on Linux | STM32duino wiki, Upload methods |
| USB classes in the core | CDC and HID only. No mass storage, no DFU runtime class | libraries/USBDevice/src listing |
| USB CDC fixes still landing | "fix(cdc): stop arming OUT endpoint with a NULL buffer" in 3.1.0 | release notes |
| EEPROM | Flash emulation. "whole sector/page erased and written for each write operation. Can be very long". Buffered API provided | STM32duino wiki, API |
| DSP | CMSIS_DSP is a bundled library | libraries listing |

### 3.3 Exit paths

| Path | State | Source |
|---|---|---|
| Arduino core on Zephyr (Arduino's own) | 1.0.0 on 2026-09-02. 1.1.0 on 2026-10-29. Variants include `arduino_uno_q_stm32u585xx`, Giga R1, Portenta H7, Opta (all STM32) | https://github.com/arduino/ArduinoCore-zephyr |
| Zephyr | Upstream boards exist for nucleo_l476rg, nucleo_u575zi_q, nucleo_u385rg_q. The U385 port was signed off by an ST engineer. 17,179 stars, pushed 2026-11-24 | docs.zephyrproject.org board pages, GitHub API |
| PlatformIO | platform-ststm32 v20.0.0 on 2026-08-31. Pins the STM32duino 3.0 line and a Zephyr package. 285 open issues and PRs | GitHub API, platform.json |
| Bare STM32Cube | The core is built on the STM32Cube packages, which ST updates (CubeF0 and CubeF3 updated in 3.1.0) | release notes |
| Arduino the company | Acquired by Qualcomm, announced October 2025. Stated that Arduino keeps multi-vendor support | https://www.qualcomm.com/news/releases/2025/10/qualcomm-to-acquire-arduino-accelerating-developers--access-to-i |

### 3.4 Comparison with the AVR path and other cores

| Core | Maintainer | Releases, 24 months to 2026-11-25 | Latest release | Open issues + PRs | Last push |
|---|---|---|---|---|---|
| Arduino_Core_STM32 | ST employee | 6 | 3.1.0, 2026-11-12 | 34 | 2026-11-24 |
| MightyCore (ATmega1284P) | one volunteer (MCUdude) | 1 | v3.1.0, 2026-02-09 | 1 | 2026-02-09 |
| ArduinoCore-avr | Arduino | 2 | 1.8.8, 2026-05-21 | 368 | 2026-08-02 |
| DxCore (AVR Dx, DU) | one volunteer (SpenceKonde) | 3 | 1.6.2, 2026-04-15 | 47 | 2026-05-04 |
| Adafruit_nRF52_Arduino | Adafruit | 1 | 1.7.0, 2025-05-30 | 92 | 2026-11-24 |
| ArduinoCore-samd | Arduino | 0 | 1.8.14, 2024-01-23 | 213 | 2026-09-10 |
| ArduinoCore-renesas | Arduino | 4 or more | 1.6.0, 2026-06-03 | 118 | 2026-11-18 |
| arduino-pico (RP2040, RP2350) | one volunteer (earlephilhower) | many (4 in the last 6 weeks) | 6.4.0, 2026-11-17 | 7 | 2026-11-23 |
| arduino-esp32 | Espressif | not counted | not read | 75 | 2026-11-25 |
| Arduino_Apollo3 | SparkFun | 0 | v2.2.2rc2, 2023-11-29 | 43 | 2025-03-01 |
| SiliconLabs arduino | Silicon Labs | not counted | not read | 43 | 2026-10-20 |
| MSPM0 | none from TI found | n/a | n/a | n/a | n/a |

MightyCore detail: 13 issues opened in the 24 months, 20 commits, before the 2026 release the previous one was 2024-11-20. DxCore had no release between 2023-10-09 and 2026-03-24.

### Assessment: Arduino ecosystem

- STM32duino is in better health than any AVR core Northern Widget depends on. It has a paid maintainer, a steady release rhythm, a flat and cleared issue queue, and new contributors arriving. MightyCore is stable because the ATmega1284P is finished, and it rests on one volunteer.
- The bus factor is still one. Nearly every commit is one ST employee's. ST could reassign him. The mitigations are real: the core is a thin layer over ST's own Cube packages, PlatformIO tracks it, Zephyr supports the same parts with ST's participation, and Arduino now ships its own core for an STM32U585 board.
- The L4 is first-class. The U5 and U3 are supported at the family level and thin at the part level. Expect to write a board variant for a 64-pin U5 or a non-SMPS U3.
- The requirement that "users and existing libraries carry over" is only partly met, and the gap is at the user's desk. A user of a Margay today installs a board package and presses Upload. A user of an STM32 logger must also install STM32CubeProgrammer from ST's site, or the product must supply another path (a dfu-util wrapper, or a bootloader that takes a drag-and-drop file). Decide this before the hardware. It is the most likely source of support mail.
- Library carry-over is good for I2C, SPI and UART sensor code written against the Arduino API. It fails for anything that touches AVR registers, `avr/sleep.h`, the watchdog, or per-byte EEPROM writes.

## 4. Alternatives

### 4.1 Comparison table

Requirement line for reference: sleep at 2 to 3 uA or better, native USB, three or more UARTs, more than 16 KB RAM, floating point useful, -40 C, Arduino core, hand-buildable package, Digi-Key, not obsolete. Prices and lead times are Digi-Key, 2026-11-25. Pitch is the standard value for the package and was read from a manufacturer page only for the RA4M1. A cell marked UNVERIFIED was not read from a source.

| Part | Sleep current (mode) | Native USB | UARTs | RAM | Package | Pitch | Supply | 5 V I/O | Temperature | Arduino core | Core maintainer | Price at 1 | Lead time | Main reason for or against |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ATmega1284P (today) | 0.6 uA (power-save, 32 kHz RTC) | no | 2 | 16 KB | TQFP-44 | 0.8 mm | not read | runs at 5 V (from memory) | -40 to 85 C | MightyCore | one volunteer | $6.99 | 21 weeks | Against: fails USB, UART count and RAM |
| STM32L433CC | 1.28 uA (Stop 2, RTC) | yes | 5 | 64 KB | LQFP-48 | 0.5 mm | 1.71 to 3.6 V | most pins tolerant | -40 to 85 C | STM32duino | ST employee | $6.53 | 52 weeks | For: meets every line. Against: lead time |
| STM32L476RG | 1.67 uA (Stop 2, LSE RTC) | yes | 6 | 128 KB | LQFP-64 | 0.5 mm | 1.71 to 3.6 V | most pins tolerant | -40 to 85 C | STM32duino | ST employee | $13.12 | 52 weeks | For: meets every line with margin. Against: price, lead time |
| STM32U575 (LDO) | 6.05 uA (Stop 3, RTC) | yes | not read | 786 KB | LQFP-48/64 | 0.5 mm | 1.71 to 3.6 V | most pins tolerant | -40 to 85 C | STM32duino, Arduino Zephyr (U585) | ST employee, Arduino | $12.08 | 30 weeks | Against: misses the sleep target in stop modes |
| STM32U385 | 2.2 uA (Stop 3, all RAM) | yes | 5 | 256 KB | LQFP-64 | 0.5 mm | 1.71 to 3.6 V | most pins tolerant | -40 to 85 C | STM32duino | ST employee | $8.52 | 52 weeks | For: newest line. Against: thin stock, thin Arduino coverage |
| nRF52840 | 1.5 uA (System ON, RTC) | yes | 2 | 256 KB | aQFN-73 | UNVERIFIED | 1.7 to 5.5 V | UNVERIFIED | -40 to 85 C | Adafruit nRF52 | Adafruit | $8.31 | 16 weeks | Against: two UARTs, dual-row QFN package |
| nRF54L15 | 3.0 uA (System ON, 256 KB) | UNVERIFIED | UNVERIFIED | 256 KB | QFN-48 | UNVERIFIED | 1.7 to 3.6 V | UNVERIFIED | -40 to 105 C | none found | n/a | $4.85 | 16 weeks | Against: no Arduino core found, zero stock |
| AVR128DB64 | 0.7 uA (power-down) | no | 6 | 16 KB | TQFP-64 | 0.5 mm | 1.8 to 5.5 V | runs at 5 V, MVIO | -40 to 85 C | DxCore | one volunteer | $2.31 | 17 weeks | Against: no USB, RAM not above 16 KB, no FPU |
| AVR128DB48 | 0.7 uA (power-down) | no | 5 | 16 KB | TQFP-48 | 0.5 mm | 1.8 to 5.5 V | runs at 5 V, MVIO | -40 to 85 C | DxCore | one volunteer | $2.16 | 17 weeks | Against: same as DB64 |
| AVR64DU32 | UNVERIFIED | yes | UNVERIFIED | 8 KB | TQFP-32 | 0.8 mm | 1.8 to 5.5 V | runs at 5 V | -40 to 85 C | DxCore (USB not working) | one volunteer | $1.52 | 4 weeks | Against as main chip: 8 KB RAM. Candidate as a USB companion |
| ATmega2560 | UNVERIFIED | no | UNVERIFIED | UNVERIFIED | TQFP-100 | UNVERIFIED | UNVERIFIED | runs at 5 V (from memory) | UNVERIFIED | ArduinoCore-avr, MegaCore | Arduino, one volunteer | $18.11 | not shown | Against: no USB, price |
| SAM D21G18 | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | TQFP-48 | 0.5 mm | UNVERIFIED | UNVERIFIED | UNVERIFIED | ArduinoCore-samd | Arduino (last release 2024-01) | $4.16 | 4 to 11 weeks (Findchips) | Against: Cortex-M0+ class, official core is dormant |
| SAM D51J20 | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | TQFP-64 | 0.5 mm | UNVERIFIED | UNVERIFIED | UNVERIFIED | Adafruit SAMD | Adafruit | $6.59 | not shown | Not assessed: no datasheet read |
| SAM L21J18B | UNVERIFIED | UNVERIFIED | UNVERIFIED | 32 KB | TQFP-64 | 0.5 mm | 1.62 to 3.63 V | UNVERIFIED | -40 to 85 C | UNVERIFIED | UNVERIFIED | $6.70 | 9 weeks | Not assessed: no datasheet read |
| RP2040 | about 180 uA (dormant) | yes (from memory) | UNVERIFIED | 264 KB | QFN-56 | UNVERIFIED | 1.8 to 3.3 V | UNVERIFIED | -40 to 85 C | arduino-pico | one volunteer | $0.76 | 18 weeks | Against: sleep current two orders too high |
| RP2350 | UNVERIFIED | yes (from memory) | 2 (board-level listing) | UNVERIFIED | QFN (pin count not read) | UNVERIFIED | UNVERIFIED | UNVERIFIED | -40 to 85 C | arduino-pico | one volunteer | not read | not read | Against: no published low-power figure found |
| ESP32-S3 (module) | 7 uA (deep sleep) | yes (from memory) | 3 | UNVERIFIED | SMD module | n/a | UNVERIFIED | UNVERIFIED | UNVERIFIED | arduino-esp32 | Espressif | $5.66 | 8 weeks (Findchips) | Against: misses sleep target, RAM lost in deep sleep |
| ESP32-C6 (module) | 7 uA (deep sleep) | serial/JTAG only (from memory) | 2 (+1 LP) | UNVERIFIED | SMD module | n/a | UNVERIFIED | UNVERIFIED | UNVERIFIED | arduino-esp32 | Espressif | $5.55 | 8 weeks | Against: misses sleep target and UART count |
| TI MSPM0G3507 | 1.5 uA (STANDBY, RTC) | no | 4 | 32 KB | LQFP-64 | 0.5 mm | 1.62 to 3.6 V | UNVERIFIED | -40 to 125 C | none from TI | n/a | $3.05 | 26 weeks | Against: no USB, no FPU, no Arduino core |
| Ambiq Apollo3 Blue | UNVERIFIED | UNVERIFIED | UNVERIFIED | 384 KB | BGA-81 | UNVERIFIED | UNVERIFIED | UNVERIFIED | -40 to 85 C | Arduino_Apollo3 | SparkFun (stalled since 2023) | $6.82 | 28 weeks | Against: BGA, Arduino core stalled |
| Renesas RA4M1 | UNVERIFIED | yes | 4 | 32 KB | LQFP-64 | 0.5 mm | 1.6 to 5.5 V | runs at 5 V | -40 to 105 C | ArduinoCore-renesas | Arduino | $6.38 | 18 weeks | For: USB, 5 V, official Arduino core, "Product Longevity: 2041". Against: sleep current not verified |
| Silicon Labs EFM32PG23 | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | QFN-48 | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | SiliconLabs arduino (coverage of PG23 UNVERIFIED) | Silicon Labs | $4.76 | not shown | Not assessed: no datasheet read |
| ATmega1284P + MCP2221A bridge | 0.6 uA + bridge | via bridge | 2 | 16 KB | TQFP-44 + TSSOP-14 | 0.8 mm + UNVERIFIED | 3 to 5.5 V (bridge) | yes | -40 to 85 C | MightyCore | one volunteer | $6.99 + $2.80 | 21 and 9 weeks | For: removes FTDI, changes nothing else |
| ATmega1284P + CP2102N bridge | 0.6 uA + bridge | via bridge | 2 | 16 KB | TQFP-44 + QFN-24 | UNVERIFIED | 3 to 3.6 V (bridge) | n/a | -40 to 85 C | MightyCore | one volunteer | $6.99 + $5.15 | 21 and 52 weeks | Against: QFN, 52-week quote |

Sources for the cells: Digi-Key pages (sources log). ATmega1284P and AVR128DB datasheets (ww1.microchip.com). Nordic blog table for sleep currents (https://devzone.nordicsemi.com/nordic/nordic-blog/b/blog/posts/next-level-nrf54l-series-cutting-power-consumption-even-further). Nordic DevZone for the UART count. https://www.renesas.com/en/products/ra4m1. https://www.ti.com/product/MSPM0G3507. Espressif datasheets. Raspberry Pi datasheets and documentation. GitHub API for cores. The MCP2221A is Microchip's USB-to-UART/I2C bridge (function from memory, the Digi-Key page gave package, voltage and stock). Whether its driver behavior and DTR-reset wiring suit the Arduino bootloader was not checked. UNVERIFIED.

One fact about packages that the table makes plain: every 48-pin and 64-pin QFP candidate is at 0.5 mm pitch. Only the 44-pin and 32-pin TQFPs are at 0.8 mm. Any move off the ATmega1284P to a larger part gives up the 0.8 mm pitch.

### Assessment: ranked reading

1. STM32L4 (L433 in LQFP-48 or L476/L452 in LQFP-64) on the shared L4/U5/U3 footprint. It is the only row with no failing cell other than lead time.
2. STM32U3 on the same footprint, as the part to qualify second and move to if the L4 is ever frozen.
3. Renesas RA4M1. It is the only non-ST part that has native USB, more than three UARTs, more than 16 KB RAM, an Arduino core maintained by Arduino itself (the Uno R4), a 5 V supply range, and a published longevity date (2041). Its standby current was not verified and 32 KB RAM is modest. It is worth one day with an Uno R4 Minima and a meter before the STM32 choice is final.
4. ATmega1284P with a non-FTDI bridge. This is the minimum-change option. It solves the FT231X problem for about $2.80 and leaves the UART, RAM and FFT limits in place.
5. AVR128DB64 with a bridge. It gives 6 UARTs and true 5 V operation for $2.31. It gives no RAM gain and no floating point, and it moves the product to a one-volunteer core that went 29 months without a release.
6. nRF52840. It matches the STM32L4 on sleep, USB, RAM and FPU. It fails on UART count and on a package that a university lab cannot place by hand. It becomes interesting only if Bluetooth configuration from a phone is wanted.
7. Everything else fails a hard requirement: sleep current (RP2040, ESP32), USB (MSPM0), package (Apollo3), or evidence (RP2350, SAM L21, EFM32PG23, where the needed figures were not found).

## 5. Capabilities a low-power STM32 would open

| Capability | On the chip? | Practical under Arduino? | Evidence | Matters for a logger? |
|---|---|---|---|---|
| USB serial without a bridge | yes (L433, L476, U575, U385) | yes, in the core (CDC) | USBDevice/src/cdc | Yes. This is the reason for the move |
| USB mass-storage access to the SD card | yes in principle | not in the core. Possible through Adafruit TinyUSB, which lists STM32duino among cores "without built-in support". ST forum threads report slow enumeration and PC/MCU access conflicts under the Cube stack | USBDevice listing, Adafruit_TinyUSB_Arduino README, community.st.com threads | Would matter a great deal to field users. Treat as a development project, not a free feature. Untested |
| SDMMC instead of SPI for the card | yes (L433, L476: "SDMMC interface". U575: 2) | yes, STM32SD library, ST-maintained, pushed 2026-11-20 | GitHub API | Minor. A logger writes a few kilobytes per wake. Speed matters only for mass-storage readout. Measured throughput: UNVERIFIED |
| 12-bit ADC and DAC | yes (L476: 16 channels of 12-bit ADC, 2 DAC per Digi-Key listing. U575 adds a 14-bit ADC) | yes through analogRead and analogWrite. Resolution setting under the core not checked | datasheets, Digi-Key | Useful. Could replace an external ADC for some sensors. Accuracy against the present external parts: UNVERIFIED |
| FFT with CMSIS-DSP | yes (FPU on M4F and M33F) | yes, CMSIS_DSP is bundled | libraries listing | Yes for radar waveforms. Timing for 1024 and 4096 points: UNVERIFIED. Two forum figures disagree by a factor of 16 (262,823 cycles against about 207 us at 80 MHz) |
| LPUART wake from stop | yes ("1x LPUART (Stop 2 wake-up)") | yes, `enableWakeupFrom(Uart*)`. Forces the HSI clock | datasheets, STM32LowPower README | Useful for a modem or a serial sensor that speaks first. Not needed for the DS3231 wake |
| On-chip RTC with backup domain | yes (VBAT mode 200 to 300 nA on L4) | yes, STM32RTC | datasheets, GitHub | Limited. The DS3231 is temperature-compensated and the on-chip RTC runs on a plain 32 kHz crystal. A backup, not a replacement. Accuracy comparison: UNVERIFIED |
| Hardware crypto for TLS | part-dependent. U385 has two AES coprocessors. U575 quotes a SecureMark-TLS score. Which L4 part numbers carry AES was not read (from memory: L443, L486) | no Arduino TLS library using it was identified | datasheets | Decoration for now. Cellular and Iridium modems terminate TLS themselves in most designs. UNVERIFIED for the modems in use |
| CAN | yes (L433, L476: CAN 2.0B. U575: CAN FD) | not checked | datasheets | Decoration unless a CAN sensor appears |
| 96-bit unique ID | yes (L433, L476, U575) | yes. 3.1.0 carries a unique-ID fix for L0 and L1, which shows the API is in use | datasheets, release notes | Yes. A free serial number for the NW device specification |
| ROM bootloader with USB DFU | yes: "USART, I2C, SPI, CAN or USB ... through DFU" (L433, L476, U575) | upload path exists through STM32CubeProgrammer | datasheets, wiki | Yes. The bootloader is in ROM and cannot be erased by a bad sketch. This removes the "bricked bootloader" failure of the AVR |
| Secure boot and TrustZone | U5 and U3 only | not under Arduino | datasheets | Decoration for an open-source logger |

### Assessment: capabilities

The ones that change the instrument are native USB serial, the ROM DFU bootloader, more UARTs, RAM, the FPU, and the unique ID. Mass-storage access to the card would be the most visible gain for users and is the least proven under Arduino. Crypto, CAN, TrustZone and SDMMC speed are decoration for this product.

## 6. Regulatory and product considerations

| Topic | Finding | Status |
|---|---|---|
| USB-IF vendor ID, bought | Membership US$5,000 per year including a VID. Or VID alone US$6,000 with no logo rights. Non-member logo license US$3,500 per two years | Verified, https://www.usb.org/getting-vendor-id |
| pid.codes | VID 0x1209. Requires a public repository, an open source or open hardware license with a LICENSE file, and a source link. No fee stated | Verified, https://pid.codes/howto/. The USB-IF's view of pid.codes is not stated there |
| ST sub-licensed PID under VID 0x0483 | Forum reports: requested through ST sales or a distributor. "free, but limited to small projects". Slow. Products would be listed under STMicroelectronics and carry no USB logo rights | Forum-level only. Current official terms UNVERIFIED. Ask ST |
| FCC Part 15B, measurement range | Highest frequency 1.705 to 108 MHz: measure to 1000 MHz. 108 to 500 MHz: measure to 2000 MHz | Verified, 47 CFR 15.33(b)(1) via law.cornell.edu |
| What the clock change does | An ATmega1284P at 8 or 16 MHz and an STM32L4 at up to 80 MHz with 48 MHz USB sit in the same bracket. An STM32U5 run at 160 MHz moves to the 2000 MHz bracket | Derived from the table above. Emission levels themselves need a measurement |
| FCC exemptions | 15.103(c) exempts "A digital device used exclusively as industrial, commercial, or medical test equipment". 15.103(h) exempts devices below 1.705 MHz that are not AC-powered, directly or indirectly | Text verified. Whether a field data logger with a USB port qualifies under (c) needs a lawyer or a test lab |
| Class A or Class B, and the authorization procedure | Not researched | Needs a test lab |
| Cellular and Iridium modems | Intentional radiators with their own module approvals. Integration conditions not researched | Needs a test lab |
| CE EMC (which harmonized standard, immunity tests) | Not researched | Needs a test lab |
| USB as a new cable port | A USB cable is a new radiating and ESD-exposed conductor that the FTDI design already had. No change in kind | Reasoning only |
| RoHS and REACH | STM32L072 datasheet states "All packages are ECOPACK2". Declarations for the candidate parts not retrieved | Needs manufacturer declarations per part |
| Export classification | See section 2.4 | UNVERIFIED |

### Assessment: regulatory

Nothing here blocks the move, and little of it is caused by the move. The product already has a USB port and a clock above 1.705 MHz. The new decisions are the USB identity and whether to run the core above 108 MHz. For an open-source instrument pid.codes is the fitting route and costs nothing. Keeping the system clock at or below 80 MHz (which the L4 enforces and the U3 allows) keeps the product in the measurement bracket it is in today.

## 7. The case against

### The argument for staying on the ATmega1284P for another generation

The ATmega1284P is a finished part on a finished core. It sleeps at 0.6 uA with its RTC running, which no stop mode on any candidate beats. It is in stock at Digi-Key at 8,279 pieces against 2,178 for the STM32L476, at a 21-week factory lead time against 52. Its 0.8 mm pitch is the only package in this study that a student can solder with confidence. Every Northern Widget library, test harness, simulator model and field procedure is written for it, and the users already know how to upload to it with nothing but the Arduino IDE.

The problem that started this question is narrow. The FT231X is single-source and hard to buy. A Microchip MCP2221A bridge is in stock (3,612 at Digi-Key, 9 weeks, $2.80) and removes that problem without touching the core. The third UART can come from a software serial port or an I2C UART bridge on the few boards that need a modem and two serial sensors together.

Against that, the move brings a year-long quoted lead time from a vendor that was the emblem of the last shortage and is tightening again in 2026. It brings a 3.6 V maximum supply, which matters if any sensor bus on the product runs at 5 V (not checked here). It brings an upload procedure that needs an ST program installed by hand, flash-emulated EEPROM, a 0.5 mm package, and a rewrite of every piece of code that touches a register. It brings these to a small team that also has Margay to support. The workspace notes describe Okapi as a prototype with no units in the field and telemetered logging as its priority. A core change delays that by the length of the port.

### The conditions under which that argument fails

1. Radar waveform processing becomes a product requirement. A 4096-point float FFT needs 16 KB for the samples alone, which is all the RAM the ATmega1284P has, and it has no floating-point unit.
2. A deployment needs a modem, a serial sensor and a console at once, with hardware flow control. Two hardware UARTs do not stretch to that reliably.
3. The firmware outgrows 16 KB of RAM for other reasons: TLS buffers, a file-system cache, a larger sensor table.
4. The ATmega1284P itself becomes hard to buy or is marked not recommended for new designs. Its status at Microchip could not be read (page blocked). Digi-Key lists it Active.
5. The port turns out to be cheap. If the sensor libraries already compile against the Arduino API for a Nucleo-L476RG with little change, the cost side of the argument is smaller than it looks. That is a one-day test.
6. Users ask for the card to appear as a USB drive. No bridge chip provides that.

### Assessment

The argument for staying is sound for Margay and weaker for Okapi. Margay is small, shipped, and has no need the ATmega1284P fails. Okapi is the telemetry logger, and conditions 1 and 2 describe what it is for. The evidence supports a staged reading: fix the FTDI problem on the AVR design now with a bridge, and treat the STM32L4 as the Okapi core to be earned by two cheap tests (compile the existing libraries for a Nucleo-L476RG, and measure stop current and wake behavior with STM32LowPower). The evidence does not support moving Margay.

## Everything left UNVERIFIED

1. The 2026 longevity table (expected "January 2036"). Only the 2025-09-11 capture was read.
2. What ST intends for the STM32L4 line.
3. Regulator condition (LDO or SMPS) behind the STM32U385 stop-mode figures. STM32U0 and STM32G0B1 stop currents. Any -40 C current figure.
4. USART count on the STM32U575.
5. Which stop mode STM32LowPower's `deepSleep()` selects, and the current it reaches in practice.
6. CMSIS-DSP FFT execution time at 1024 and 4096 points on an L4 or U5.
7. Dated STM32 prices and peak broker prices for 2021 to 2023, and the date of recovery.
8. Whether Digi-Key's "52 weeks" is a real quote or a ceiling value.
9. Which ST fab makes each candidate family. ST's assembly and test site names.
10. Export classification (ECCN) of the candidate parts. Tariff exposure by destination.
11. Existence and quality of any pin-compatible clone of the L4, U5 or U3.
12. Standby currents, UART counts and USB details for SAM D21, SAM D51, SAM L21, AVR64DU32, ATmega2560, RP2350, Apollo3, EFM32PG23, and the RA4M1 standby current. nRF54L15 USB and UART count.
13. Package pitch for all parts except the RA4M1 (standard values used).
14. ATmega1284P lifecycle status at Microchip, and Microchip's obsolescence policy text.
15. ST's current terms for sub-licensing a PID.
16. Whether an MCP2221A works as a drop-in for the FT231X with the Arduino auto-reset upload.
17. All CE, FCC class, RoHS and REACH specifics.
18. Launch months for STM32WL, WB and WBA. Wikipedia is the only source for several launch years, and it contradicts itself on the L4+.

## What could not be checked

- st.com (all pages time out) and microchip.com product pages (HTTP 403). ST documents were read from Wayback captures, the newest of which are dated in the sources log. Three captures were truncated to 10 pages (U385 datasheet, AN5372, AN6051). The needed tables were within those pages for the two application notes and were not for the U385.
- Mouser, Octopart and eCFR were blocked. Lead times and stock come from Digi-Key only.
- Nothing was measured. No board was powered, no sketch was compiled, and no upload was tried.

## Appendix: running findings as recorded during research

Kept as written. One correction: the line that says stop currents "multiply by about 13 from 25 C to 85 C" is right for the STM32L476 (1.18 to 15.4 uA) and overstated for the STM32U575 Stop 3 on LDO (5.60 to 50.5 uA, a factor of about 9).

- GitHub API, read 2026-11-25. Arduino_Core_STM32: 3388 stars, 34 open issues+PRs, last push 2026-11-24. Releases in the last 24 months (2024-11-25 to 2026-11-25): 2.10.0, 2.10.1, 2.11.0, 2.12.0, 3.0.0, 3.1.0 (six; 2.9.0 on 2024-11-22 falls three days outside). Every release since 2017 was published by one account, fpistm.
- MightyCore: 716 stars, 1 open issue+PR, last push 2026-02-09. Releases in the same 24 months: v3.1.0 (2026-02-09) only; v3.0.3 was 2024-11-20. One maintainer, MCUdude.
- STM32LowPower library: releases 1.3.0 (2024-11-27), 1.4.0, 1.5.0, 2.0.0 (2026-07-24).
- ST longevity rule (ST community article, 2025-12-19): 10 years, renewed each January; a part that leaves the program keeps its last date. Official table not reachable from this machine (st.com timed out).
- STM32duino maintainer: fpistm = Frederic Pillon, GitHub profile company "STMicroelectronics"; 3350 of the contributions, next contributor 156 (ABOSTM). One ST employee carries the core. (GitHub API, 2026-11-25)
- STM32duino issue flow: 77 issues opened and 74 closed in 2024-11-25..2025-11-24; 75 opened and 80 closed in 2025-11-25..2026-11-25; 18 open issues and 16 open PRs today. Flat, and kept clear.
- STM32duino board table (docs/supported-boards/index.md, 2026-11-25): 1388 rows. Generic L4: 87 rows, including LQFP-48 and LQFP-64 parts. Generic U5: 16 rows; U575/U585 only in 48-pin, 144-pin, BGA; U535/U545 have pin-map folders but no board entry. Generic U3: 9 rows (U375/U385, 64-pin "Q" SMPS and 100-ball).
- Supply, 2026: Findchips (2026-06-24) reports STM32F103C8T6 at 30 to 31 weeks at authorized distributors, an ST MCU price increase of 5 % effective April 26, 2026, and a Supplyframe MCU/MPU price index of 215.2 against a 2020 baseline. A second tightening is under way in 2026; it is reported for the F1, not for L4/U5 (not checked there by that article).
- STM32 Summit 2026 (Electronic Design, 2026-11-10): new STM32A, STM32G5, STM32H7P; nothing announced for U or L lines in that coverage.
- Digi-Key, fetched 2026-11-25: STM32L476RGT6 2,178 in stock, $13.12 @1, $8.73 @100, manufacturer standard lead time 52 weeks. STM32L433CCT6 4,838 in stock, $6.53 @1, $4.18 @100, 52 weeks. STM32U575CIT6 4,123 in stock, $12.08 @1, $7.99 @100, 30 weeks. STM32U385RGT6Q 345 in stock, $8.52 @1, $5.54 @100, 52 weeks. STM32U575RIT6: lead time 52 weeks, $11.81 @1; stock not readable. All "Active". Stock exists today; the factory lead time is quoted at one year on four of five parts.
- ST 10-year table, Wayback capture of 2025-09-11 (the newest capture): every Active part in L4, L4+, U5, U0, L0, G0, G4, L5, WL, WB, WBA is listed "January 2035"; U3 "March 2035". The same table shows what a family leaving the program looks like: 25 STM32L1 parts are NRND and frozen at "January 2032" while 62 L1 parts still roll. The 2026 renewal (to January 2036) is UNVERIFIED.
- ST's commitment text carries an escape clause: on "significant volume decrease, technology or manufacturing changes" ST may switch "to a comparable product, another technology or a different manufacturing facility" by PCN. The commitment is to supply, not to an unchanged die.
- ATmega1284P-AU at Digi-Key 2026-11-25: 8,279 in stock, $6.99 @1, $5.80 @100, lead time 21 weeks, Active. AVR128DB48-I/PT $2.16 @1, 17 weeks. AVR64DU32-I/PT $1.52 @1, 713 in stock, 4 weeks.
- STOP-MODE CURRENT, datasheet tables (typ, 3.0 V, 25 C). STM32L476 Stop 2: 1.18 uA without RTC, 1.67 uA with RTC on an LSE crystal (DS10198 Rev 11, Table 45). STM32U575 on LDO (the non-SMPS package, the one that keeps the L4 pinout): Stop 2 9.05 uA, Stop 3 5.60 uA (DS13737 Rev 10, Tables 55 and 61, 8 KB SRAM retained). STM32U575 on SMPS ("Q" package): Stop 2 3.90 uA, Stop 3 2.15 uA with RTC on LSI (Tables 58 and 64). The U5 front-page "1.9 uA Stop 3" is an SMPS, 16 KB-retention figure. The L4 in Stop 2 with full 128 KB RAM retained draws less than the U5 does in any stop mode.
- Temperature: all of these multiply by about 13 from 25 C to 85 C (L476 Stop 2: 1.18 to 15.4 uA; U575 Stop 3 LDO: 5.60 to 50.5 uA). Cold reduces them; the tables do not give a -40 C column.
- Below stop: L476 Standby 120 nA, Shutdown 30 nA; U575 Standby 210 nA, Shutdown 160 nA. RAM is lost; wake is a reset. With an external DS3231 on a wake-up pin this is a usable mode and puts both families far under the 2 to 3 uA target.
- STM32U385 (DS14830 Rev 2, Feb 2025): Stop 3 1.6 uA (8 KB) / 2.2 uA (full 256 KB RAM); Stop 2 3.8 / 4.5 uA. Regulator condition for those figures not read.
- FOOTPRINT HEDGE (ST AN5372 Rev 2; AN6051 Rev 2, Feb 2026): in LQFP48 and LQFP64, non-SMPS STM32U5 (U575/585) and non-SMPS STM32U3 (U356/366, U375/385, U3B5/3C5) are pin-to-pin compatible with STM32L4 except one pin: PB11 (pin 30 on LQFP64, pin 22 on LQFP48) becomes VCAP. A board that leaves that pin for a capacitor footprint can be populated with L4, U5 or U3. SMPS ("Q") packages are a different pinout and are not interchangeable. Software is a separate matter: U3 SPI registers are "entirely incompatible" with L4 and DMA differs, which the Arduino core hides and bare register code does not.
- The hedge has a price: the pin-compatible (LDO) U5 is the one with 5.6 to 9 uA stop current. The low-current U5 is the SMPS package, which gives up the common footprint.
- Launch dates (Wikipedia STM32 page, secondary): L0 2014-02; L4 2015; L4+ 2017-11 (infobox says 2016); L5 2018-10; G0 2018; G4 2019; U5 2021-02; U0 2024-03; U3 2025-03 (ST press release 2025-03-04). WL, WB, WBA dates still to find.
- Arduino itself changed owner: Qualcomm announced the acquisition in October 2025. No evidence found of an effect on third-party cores.
- STM32duino USB classes: the core ships CDC (serial) and HID only. There is no USB mass-storage class. "Plug in the logger and the SD card appears as a drive" is not available out of the box under STM32duino (GitHub contents API, 2026-11-25).
- CMSIS-DSP is bundled in the STM32duino core (libraries/CMSIS_DSP). STM32SD (SDMMC + FatFs), STM32RTC and STM32LowPower are ST-maintained and were pushed within the last three weeks.
- Arduino's own Zephyr-based core reached 1.0.0 on 2026-09-02 and carries a variant named arduino_uno_q_stm32u585xx: Arduino's current flagship board uses an STM32U585 as its microcontroller. That gives the U5 a second, Arduino-owned core besides STM32duino.
- PlatformIO's ststm32 platform is alive (v20.0.0, 2026-08-31) and pins the STM32duino 3.0 line.
- Other cores, same day: Apollo3 Arduino core stalled (last release 2023); official SAMD core last released 2024-01; nRF52 Adafruit core last released 2025-05; arduino-pico very active; ArduinoCore-avr woke up in 2026 after a 3-year gap.
- STM32duino upload: every non-ST-Link path (SWD, serial, USB DFU) calls STM32CubeProgrammer, which the user must download from ST and install by hand; it is not delivered by the Arduino Boards Manager. This is the largest end-user friction against the "users carry over" requirement. (STM32duino wiki, Upload methods)
- STM32duino EEPROM is flash emulation: each unbuffered write erases and rewrites a whole page. Code that calls EEPROM.write() per byte on the AVR must move to the buffered API or an external EEPROM/FRAM.
- STM32LowPower: pin wake and UART wake exist; I2C wake "currently not available"; library 2.x needs core 3.x.
- CMSIS-DSP FFT timing: no reliable published figure found for 1024 or 4096 points. Two forum numbers disagree by 16x. UNVERIFIED; measure on a Nucleo.
