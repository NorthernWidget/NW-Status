STATUS: COMPLETE

# STM32 core upgrade: hardware-side study for Okapi and Margay (2026-11-25)

Findings were appended as they were confirmed, so the sections run in the order of the work: section 0 is the boards as built, section 1 (1a to 1e) the candidate parts, section 2 the pin budget, section 3 the schematic changes, section 4 assembly, section 5 the pluses and minuses for each board, then the Assessment and the list of what is unverified. Sources are logged in `2026-11-25-hardware-sources-log.md`. Nothing in any repository was changed.

Candidates named in answer to question 1: STM32L452RET6 (LQFP64) with STM32L452CEU6 (UFQFPN48); STM32U535RET6 with STM32U535CEU6; STM32U385RGT6 with STM32U385CGU6; STM32U575RIT6 with STM32U575CIU6. Siblings looked at: STM32L433, STM32L476, STM32L496, STM32L4P5 (L4+), STM32U083 (U0, no FPU), STM32U375.

## 0. Workspace facts (measured from the netlists, 2026-11-25)

Method: `kicad-cli sch export netlist --format kicadsexpr` of `Project-Okapi/Hardware/KiCAD-10import/Okapi.kicad_sch` (repository HEAD 8e5b954) and of `Project-Margay/Hardware/KiCAD/Margay.kicad_sch` (HEAD 74eb104), parsed with a script in the scratch directory (`stm32-hw/nets.py`). Board facts from the `.kicad_pcb` files and the production BoMs.

### 0.1 Correction to the brief: the ATmega1284P on both boards is the 0.5 mm QFN, not the 0.8 mm TQFP

| Fact | Okapi | Margay | Source |
|---|---|---|---|
| MCU reference | IC1 | U1 | netlists |
| MCU order code | ATMEGA1284P-MUR | ATMEGA1284P-MUR | `Project-Okapi/Production/Okapi_BoM_0v7_2026-11-13.csv` line 23; `Project-Margay/Production/Margay_BoM_3v0_-_2026-11-04.csv` line 19 |
| Footprint | nw-cold-silicon:MLF44-TH | nw-cold-silicon:MLF44-TH | netlists |
| Pad pitch in the footprint | 0.5 mm | same footprint | `Okapi.kicad_pcb`, IC1 pads 1 to 3 at y = -2.5, -2.0, -1.5 mm |
| Pad rows at | +/-3.325 mm from center (a 7 x 7 mm body) | same footprint | `Okapi.kicad_pcb` |
| Exposed pad | yes (pad TH, on GND) | yes | netlists |

The "-MU" suffix is Microchip's 44-pad VQFN/MLF. Both boards therefore already carry a 0.5 mm pitch, no-lead MCU with an exposed pad, plus other 0.5 mm QFNs (FT231XQ QFN-20, MCP23018 QFN-24 on Okapi). The comparison "0.5 mm LQFP against 0.8 mm TQFP" in question 4 does not describe the boards as built. A 0.5 mm LQFP has visible leads and is easier to inspect and rework than the part fitted today.

### 0.2 Okapi: what each ATmega1284P pin does (IC1, 44 pads + exposed pad)

| IC1 pad | AVR pin | Net | Goes to | Function |
|---|---|---|---|---|
| 9 | PD0 RXD0 | RX | R38 (330 R) to U23 FT231X TXD; MS1 pin 15; J9 pin 36 | UART0 RX: USB bridge and both telemetry sockets |
| 10 | PD1 TXD0 | TX | R40 (330 R) to U23 RXD; MS1 pin 14; J9 pin 38 | UART0 TX: same |
| 11 | PD2 RXD1 | RX_EXT | U29 A4, U42 A1 (TXS0104) to J1 pin 3 and J3 pin 3 | UART1 RX: PRIME and SEC sensor terminals (one UART, two ports in parallel) |
| 12 | PD3 TXD1 | TX_EXT | U29 A3, U42 A2 to J1 pin 4 and J3 pin 4 | UART1 TX: same |
| 13 | PD4 | GPIO_0 | U29 A1 to J1 pin 6 | sensor GPIO, PRIME |
| 36 | PA1 ADC1 | GPIO_1 | U29 A2 to J1 pin 5 | sensor GPIO, PRIME |
| 43 | PB3 | GPIO_2 | U42 A4 to J4 pin 7 | sensor GPIO, SEC |
| 35 | PA2 ADC2 | GPIO_3 | U42 A3 to J4 pin 8 | sensor GPIO, SEC |
| 19 | PC0 SCL | SCL | 13 on-board parts | I2C clock |
| 20 | PC1 SDA | SDA | U24 (SN74LVC1G3157) common | I2C data, through an analog switch |
| 24 | PC5 | SDA_CTRL | U24 select | chooses on-board SDA_OB or external SDA_EXT |
| 1 | PB5 MOSI | MOSI | ISP1, U25 buffer (to SD and sockets), U27 (to J2) | SPI |
| 2 | PB6 MISO | MISO | ISP1, SD1, MS1, J9, U27 | SPI |
| 3 | PB7 SCK | SCK | ISP1, U25, U27 | SPI |
| 44 | PB4 SS | SD_CS | U25 to SD1 | SD chip select |
| 37 | PA0 | CS_EXT | U27 to J2 pin 6 | external SPI chip select |
| 41 | PB1 | SD_CD | SD1 card detect, R41 | input |
| 42 | PB2 INT2 | RTC_INT | RTC1 (DS3231M) SQW | wake from the clock |
| 34 | PA3 | LOG_INT | S3 LOG button, R45 | wake from the button |
| 33 | PA4 | GLOBAL_INT | U41 (MCP23018) INTA | expander interrupt |
| 30 | PA7 | PARTICLE_RTS | MS1 pin 19, J9 pin 42 | telemetry handshake |
| 31 | PA6 | PARTICLE_CTS | MS1 pin 20, J9 pin 40 | telemetry handshake |
| 32 | PA5 | PARTICLE_GPIO | MS1 pin 10, J9 pin 43 | telemetry busy line |
| 14 | PD5 | LED1 | R44 | RGB LED channel |
| 15 | PD6 | LED2 | R42 | RGB LED channel |
| 16 | PD7 | LED3 | R43 | RGB LED channel |
| 23 | PC4 | ALIVE_LED | R37 | LED |
| 40 | PB0 | ~LED_EN | U45 (PCA9634) ~OE, R18 | LED driver enable |
| 21 | PC2 | C0 | U16, U40 (XOR gives POWER_EN) | power-rail control |
| 22 | PC3 | C1 | U16, U40 | power-rail control |
| 25 | PC6 | EN_BUS_SEC | U14 AND gate, R24 | sensor bus power enable |
| 26 | PC7 | EN_BUS_PRIME | U15 AND gate, R25 | sensor bus power enable |
| 4 | RESET | RST | ISP1, S4, C39 (to DTR), R52, Q4 (module reset), U41 ~RESET | reset |
| 7, 8 | XTAL2, XTAL1 | – | XTAL1 8 MHz, C40, C41 | clock |
| 5, 17, 38, 27, 29 | VCC, AVCC, AREF | 3V3_CORE | U9 TPS79733 | supply; AREF tied to the rail |
| 6, 18, 28, 39, TH | GND | GND | – | ground |

Count: all 32 I/O pins of the 1284P are used. No pin is free. No MCU pin is an analog input in use: the four sensor analog inputs go to U33 (ADS1115, on 5V_AUX) and the analog output comes from U30 (MCP4726, on 5V_AUX, reference D6 LM4040 2.5 V).

MCP23018 (U41, address 0x20) carries 15 further lines: PG_LDO, 3V3_AUX_PG, LBI (U3 low-battery), CSA_~ALERT (PAC1934 SLOW/ALERT), V_HP_SYNC, FAULT_SEC, PARTICLE_EN (open drain to Q3), GPA0 (via R68), BMS_CTR, MPPT_CHRG, MPPT_FAULT, FAULT_PRIME, BUS_LOGIC_EN_PRIME, ADC_EXT_ALERT, BUS_LOGIC_EN_SEC. GPA2 is unconnected (planned for PARTICLE_PG, issue #63). INTB is unconnected.

Total logic lines today: 32 on the MCU + 15 on the expander = 47, before the v0.8 additions.

Other facts used later:

| Fact | Value | Source |
|---|---|---|
| USB bridge | U23 FT231XQ-R, QFN-20; DTR through C39 to RST; CBUS1, CBUS2 drive LEDs through R39, R36 | netlist |
| USB connector | J10 USB-C (GCT USB4105-GF-A), D+/D- through R34, R35 with C23, C24; CC1, CC2 through R84, R85 | netlist, BoM line 31 |
| USB ESD protection on J10 | none found on the D+/D- nets | netlist: D+ net holds only C24, J10, R35 |
| Core regulator | U9 TPS79733DCKR, output 3V3_CORE | netlist, BoM line 83 |
| RTC | RTC1 DS3231MZ+, VCC on 3V3_AUX (switched), VBAT on coin cell BT1, SQW to IC1 PB2, 32KHZ pin unconnected | netlist |
| Identity storage today | ATmega EEPROM, 8 bytes (Schema 0); Schema 1 Page 0 is 32 bytes | Project-Okapi README lines 577 to 623 |
| FRAM | U35 MB85RC512T, I2C 0x50, on 3V3_CORE | netlist, README line 161 |
| Sensor-terminal level shifting | U27, U29, U42 TXS0104 and U28, U36 TCA9406 between 3V3_CORE_ISO and VBUS_PRIME / VBUS_SEC (3.3 V or 5 V by slide switch) | netlist |
| Signals that reach a terminal without a translator | none of the MCU's: every MCU line to J1 to J4 passes U27, U29, U42 (TXS0104) or U28, U36 (TCA9406) | netlist |
| Footprints by side | 242 top, 8 bottom | `Okapi.kicad_pcb` |
| README sleep current | 80 uA on primary power, 4 uA on backup power | Project-Okapi README lines 63 to 64 (not re-measured here) |

### 0.3 Margay: what each ATmega1284P pin does (U1)

| U1 pad | AVR pin | Net | Goes to | Function |
|---|---|---|---|---|
| 9, 10 | PD0, PD1 | RX, TX | R7, R9 to U2 FT231X | UART0: USB only |
| 11, 12 | PD2, PD3 | RX_EXT, TX_EXT | J2 pins 4, 3 direct | UART1: screw terminal, no translator |
| 19, 20 | PC0, PC1 | SCL, SDA | RTC1, U12 BME280, U14 MCP3421, J2 pin 10; SDA through U4 switch | I2C |
| 24 | PC5 | SDA_CTRL | U4 select | I2C on-board/external select |
| 1, 2, 3, 44 | PB5, PB6, PB7, PB4 | MOSI, MISO, SCK, SD_CS | ISP1, U5 buffer, J1 SD card | SPI and SD |
| 41 | PB1 | SD_CD | J1 card detect | input |
| 42 | PB2 | RTC_INT | RTC1 SQW | wake |
| 33 | PA4 | LOG_INT | S2 | wake |
| 30 | PA7 | WD_WAKE | U3 TPL5010 WAKE | watchdog |
| 26 | PC7 | WD_HOLD | U3 DONE | watchdog |
| 37 | PA0 ADC0 | ADC_EXT_A0 | J2 pin 5 direct | on-chip ADC input (the "8-bit ADC" GPIO) |
| 43 | PB3 OC0A | GPIO_EXT_D0 | J2 pin 6 direct | GPIO/PWM |
| 35 | PA2 ADC2 | BAT_SENSE | R22/R23 divider | on-chip ADC |
| 34 | PA3 ADC3 | VREF | U13 MAX6070 1.8 V reference, J3 pin 6 | on-chip ADC reads the reference |
| 21 | PC2 | PG | U6 TPS797 PG | input |
| 22 | PC3 | VBAT_SW_CTRL | U8 TPS22916 EN | output |
| 25 | PC6 | 3V3_AUX_CTRL | U7 TPS7A05 EN | output |
| 13 | PD4 | VSWITCH_CTRL | U11 MIC94094 EN | output |
| 14, 15, 16, 23 | PD5, PD6, PD7, PC4 | LEDs | R13, R11, R12, R6 | four LED lines |
| 31, 32, 36, 40 | PA6, PA5, PA1, PB0 | unconnected | – | 4 spare pins |

28 of 32 I/O pins used. Parts: 84 components, 80 on top, 4 on the bottom (J1 SD socket, LOGO1, JP1, JP2) per `Margay.kicad_pcb`. The README states sleep current "IQ = 1.68 uA" for v2.2 (README v2.2 features; not re-measured here). J2 pins 3 to 6 (TX_EXT, RX_EXT, ADC_EXT_A0, GPIO_EXT_D0) connect straight to MCU pins on the 3.3 V rail with no series part or translator.

## 1a. Digi-Key figures as fetched (2026-11-25, WebFetch of each product page; running table, more rows appended below as fetched)

| Part | Digi-Key number | In stock | Status | Lead time | Price at 1 | Price at 100 | Package | Temp | Source |
|---|---|---|---|---|---|---|---|---|---|
| STM32L452RET6 | 497-17219-ND | 0 | Active | 52 weeks | $8.79 | $5.72710 | 64-LQFP 10 x 10 | -40 to 85 C | digikey.com/en/products/detail/stmicroelectronics/STM32L452RET6/6621836 |
| STM32U575RIT6 | 497-STM32U575RIT6-ND | not shown on the fetched page | Active | 52 weeks | $11.81 | $7.83500 | 64-LQFP 10 x 10 | -40 to 85 C | digikey.com/en/products/detail/stmicroelectronics/STM32U575RIT6/18085748 |
| STM32U385RGT6 | 497-STM32U385RGT6-ND | 0 (960 expected 16-Dec-2026) | Active | 52 weeks | $8.00 | $5.18020 | 64-LQFP 10 x 10 | -40 to 85 C | digikey.com/en/products/detail/stmicroelectronics/STM32U385RGT6/26254380 |
| STM32U535RET6 | 497-STM32U535RET6-ND | 0 (1 expected 06-Jan-2027) | Active | 52 weeks | $8.49 | $5.51530 | 64-LQFP 10 x 10 | -40 to 85 C | digikey.com/en/products/detail/stmicroelectronics/STM32U535RET6/21349099 |
| STM32U083RCT6 | not captured | 0 (160 expected 15-Dec-2026) | not captured | not captured | $4.39 | not captured | 64-LQFP | not captured | digikey.com/en/products/result?keywords=STM32U083RCT6 |
| STM32L452CEU6 | 497-17218-ND | not shown | not captured | not captured | $8.38 | $5.18154 at 260 | 48-UFQFPN 7 x 7 | not captured | digikey.com/en/products/result?keywords=STM32L452CEU6 |
| STM32L433RCT6 | not captured | not shown | not captured | not captured | $7.04 | not captured | 64-LQFP | not captured | search page only |
| STM32L496RGT6 | not captured | not shown | not captured | not captured | $13.53 | not captured | 64-LQFP | not captured | search page only |
| STM32U575CIU6 | not captured | not shown | not captured | not captured | $11.39 | not captured | 48-UFQFPN | not captured | search page only |

Digi-Key's parametric fields for the same pages: STM32L452RET6 160K RAM, 512KB flash, 52 I/O; STM32U575RIT6 784K RAM, 2MB flash, 51 I/O; STM32U385RGT6 256K RAM, 1MB flash, 47 I/O; STM32U535RET6 274K RAM, 512KB flash, 51 I/O.

## 1b. Low-power currents from the datasheet tables (running; typical values, uA, RTC disabled unless stated)

A finding that changes how the headline figures read: on STM32U5 and STM32U3 the figures on page 1 of the datasheet are those of the SMPS (switching regulator) tables. The plain order codes (for example STM32U385RGT6, STM32U535RET6) have no SMPS pins; ST's pin data shows VCAP at pad 30 and no VLXSMPS pad. The SMPS exists only on the "Q" order codes (for example STM32U575RITxQ: pads 28 VLXSMPS, 29 VDDSMPS, 30 VSSSMPS, 31 and 62 VDD11), which need an external inductor and lose four I/O (47 against 51 on LQFP64). Source: ST STM32_open_pin_data, files STM32U575RITx.xml and STM32U575RITxQ.xml.

| Part family | Mode | Regulator | VDD | 25 C typ | 55 C typ | 85 C typ | 85 C max | Table |
|---|---|---|---|---|---|---|---|---|
| STM32U385 | Stop 2, 8 KB SRAM kept | LDO | 3.3 V | 13 | 43 | 130 | 390 | DS14830 Rev 2, Table 49 |
| STM32U385 | Stop 2, all SRAM kept | LDO | 3.3 V | 15.5 | 51.0 | 160 | 480 | DS14830 Rev 2, Table 49 |
| STM32U385 | Stop 2, 8 KB SRAM kept | SMPS | 3.3 V | 3.8 | 12.5 | 37.5 | 120 | DS14830 Rev 2, Table 52 |
| STM32U385 | Stop 3, 8 KB SRAM kept | LDO | 3.3 V | 4.90 | 16.5 | 53.0 | 160 | DS14830 Rev 2, Table 55 |
| STM32U385 | Stop 3, all SRAM kept | LDO | 3.3 V | 7.30 | 23.5 | 79.0 | 240 | DS14830 Rev 2, Table 55 |
| STM32U385 | Stop 3, 8 KB SRAM kept | SMPS | 3.3 V | 1.60 | 5.0 | 16 | 48 | DS14830 Rev 2, Table 58 |
| STM32U385 | Stop 3, all SRAM kept | SMPS | 3.3 V | 2.20 | 6.8 | 22.5 | 68 | DS14830 Rev 2, Table 58 |
| STM32U385 | Standby, no IWDG | – | 3.3 V | 0.41 | 1.0 | 3.2 | 8.0 | DS14830 Rev 2, Table 61 |
| STM32U385 | Standby, no IWDG, ULPMEN = 1 | – | 3.3 V | 0.33 | 0.9 | 3.2 | 8.0 | DS14830 Rev 2, Table 61 |
| STM32U385 | Shutdown | – | 3.3 V | 0.36 | 0.9 | 3.0 | 7.4 | DS14830 Rev 2, Table 63 |
| STM32U385 | Shutdown, RTC on LSE crystal (low drive) | – | 3.3 V | 0.73 | 1.4 | 3.4 | not given | DS14830 Rev 2, Table 63 |
| STM32U535 | Stop 2, 8 KB SRAM kept | LDO | 3.3 V | 7.85 | 22.00 | 57.00 | 180 | DS14217 Rev 4, Table 55 |
| STM32U535 | Stop 2, all SRAM kept | LDO | 3.3 V | 12.00 | 32.50 | 86.50 | 260 | DS14217 Rev 4, Table 55 |
| STM32U535 | Stop 2, 8 KB SRAM kept | SMPS | 3.3 V | 3.05 | 7.9 | 23.5 | 69 | DS14217 Rev 4, Table 58 |
| STM32U535 | Stop 3, 8 KB SRAM kept | LDO | 3.3 V | 4.60 | 12.5 | 40.5 | 120 | DS14217 Rev 4, Table 61 |
| STM32U535 | Stop 3, all SRAM kept | LDO | 3.3 V | 7.70 | 20.5 | 73.0 | 220 | DS14217 Rev 4, Table 61 |
| STM32U535 | Stop 3, 8 KB SRAM kept | SMPS | 3.3 V | 1.55 | 4.40 | 14.5 | 42 | DS14217 Rev 4, Table 64 |
| STM32U535 | Standby, no IWDG | – | 3.3 V | 0.59 | 1.37 | 4.49 | 11 | DS14217 Rev 4, Table 67 |
| STM32U535 | Standby, no IWDG, ULPMEN = 1 | – | 3.3 V | 0.52 | 1.33 | 4.59 | 11 | DS14217 Rev 4, Table 67 |

The U385 and U535 tables give no -40 C column; their lowest temperature column is 25 C (typ) and 25 or 30 C (max).

Continuation of the table (STM32L4 tables are given at 3 V, not 3.3 V; the L4 parts have one regulator mode in these tables and need no inductor):

| Part family | Mode | Regulator | VDD | 25 C typ | 55 C typ | 85 C typ | 85 C max | Table |
|---|---|---|---|---|---|---|---|---|
| STM32L452 | Stop 2, RTC off (all SRAM kept in Stop 2 on L4) | LDO | 3 V | 2.05 | 5.55 | 19.5 | 43.0 | DS11912 Rev 7, Table 45 |
| STM32L452 | Stop 2, RTC on LSI | LDO | 3 V | 2.50 | 5.90 | 20.0 | 43.5 | DS11912 Rev 7, Table 45 |
| STM32L452 | Stop 2, RTC on LSE crystal, low drive | LDO | 3 V | 2.60 | 6.00 | 20.0 | not given | DS11912 Rev 7, Table 45 |
| STM32L452 | Standby, no IWDG | – | 3 V | 0.125 | 0.360 | 1.65 | 4.45 | DS11912 Rev 7, Table 48 (table in nA) |
| STM32L452 | Standby, RTC on LSI | – | 3 V | 0.510 | 0.745 | 2.00 | 5.10 | DS11912 Rev 7, Table 48 |
| STM32L452 | Shutdown | – | 3 V | 0.037 | 0.185 | 1.05 | 2.85 | DS11912 Rev 7, Table 49 (table in nA) |
| STM32L452 | Shutdown, RTC on LSE crystal, low drive | – | 3 V | 0.480 | 0.645 | 1.55 | not given | DS11912 Rev 7, Table 49 |
| STM32L433 | Stop 2, RTC off, LCD off | LDO | 3 V | 1.06 | 2.67 | 9.11 | 22.2 | DS11449 Rev 8, Table 44 |
| STM32L433 | Standby, no IWDG | – | 3 V | 0.0902 | 0.253 | 1.09 | 3.91 | DS11449 Rev 8, Table 47 |
| STM32L433 | Shutdown | – | 3 V | 0.0443 | 0.290 | 0.634 | 2.45 | DS11449 Rev 8, Table 48 |
| STM32U575 | Stop 2, smallest SRAM kept | LDO | 3.3 V | 9.30 | 24.5 | 73.0 | 220 | DS13737 Rev 10, Table 55 |
| STM32U575 | Stop 2, all SRAM kept | LDO | 3.3 V | 20.50 | 49.5 | 150.0 | 450 | DS13737 Rev 10, Table 55 |
| STM32U575 | Stop 3, smallest SRAM kept | LDO | 3.3 V | 5.30 | 15.5 | 51.5 | 160 | DS13737 Rev 10, Table 61 |
| STM32U575 | Stop 3, all SRAM kept | LDO | 3.3 V | 14.50 | 37.0 | 130.0 | 390 | DS13737 Rev 10, Table 61 |
| STM32U575 | Standby, no IWDG | – | 3.3 V | 0.75 | 1.75 | 5.68 | 14 | DS13737 Rev 10, Table 67 |
| STM32U575 | Shutdown | – | 3.3 V | 0.64 | 1.65 | 5.15 | 13 | DS13737 Rev 10, Table 69 |

Page-1 headline figures for comparison (each datasheet's Features list): STM32L452 "2.05 uA Stop 2 mode, 2.40 uA with RTC", "106 nA Standby mode (5 wakeup pins)", "375 nA Standby mode with RTC", "22 nA Shutdown mode (5 wakeup pins)", "145 nA in VBAT mode"; STM32L433 "1.0 uA Stop 2 mode, 1.28 uA with RTC", "28 nA Standby", "8 nA Shutdown"; STM32L496 "2.57 uA Stop 2 mode", "108 nA Standby", "25 nA Shutdown"; STM32L4P5 "2.95 uA Stop 2 with RTC", "42 nA Standby", "22 nA Shutdown"; STM32U535 "3.0 uA Stop 2 mode with 16-Kbyte SRAM", "1.4 uA Stop 3 mode with 16-Kbyte SRAM", "200 nA Standby mode (23 wake-up pins)", "90 nA Shutdown mode (23 wake-up pins)"; STM32U575 "4.0 uA Stop 2 mode with 16-Kbyte SRAM", "1.9 uA Stop 3 mode with 16-Kbyte SRAM", "210 nA Standby mode (24 wake-up pins)", "160 nA Shutdown mode (24 wake-up pins)"; STM32U385 "3.8 uA Stop 2 mode with 8-Kbyte SRAM", "1.6 uA Stop 3 mode with 8-Kbyte SRAM". The U5 and U3 headline Stop figures match the SMPS tables, not the LDO tables.

## 1c. Part facts from ST's pin data and datasheets (as read)

Peripheral instances, flash, RAM, I/O count and wake-up pins are from ST STM32_open_pin_data (commit 45c04599). Other rows cite the datasheet.

| Property | STM32L452RET6 | STM32L433RCT6 | STM32U535RET6 | STM32U575RIT6 | STM32U385RGT6 | STM32U083RCT6 | STM32L496RGT6 | STM32L4P5RET6 |
|---|---|---|---|---|---|---|---|---|
| Family | L4 | L4 | U5 | U5 | U3 | U0 | L4 | L4+ |
| Core | Cortex-M4 with FPU | Cortex-M4 with FPU | Cortex-M33 with FPU | Cortex-M33 with FPU | Cortex-M33 with FPU | Cortex-M0+ (no FPU) | Cortex-M4 with FPU | Cortex-M4 with FPU |
| Flash | 512 KB | 256 KB | 512 KB | 2 MB | 1 MB | 256 KB | 1 MB | 512 KB |
| RAM | 160 KB | 64 KB | 274 KB | 786 KB | 256 KB | 40 KB | 320 KB | 320 KB |
| Package | LQFP64 10 x 10 mm | LQFP64 | LQFP64 | LQFP64 | LQFP64 | LQFP64 | LQFP64 | LQFP64 |
| I/O count | 52 | 52 | 51 | 51 | 51 | 53 | 52 | 52 |
| USART/UART | USART1, USART2, USART3, UART4 | USART1, USART2, USART3 | USART1, USART3, UART4, UART5 | USART1, USART2, USART3, UART4, UART5 | USART1, USART3, UART4, UART5 | USART1 to USART4 | USART1 to 3, UART4, UART5 | USART1 to 3, UART4 |
| LPUART | LPUART1 | LPUART1 | LPUART1 | LPUART1 | LPUART1 | LPUART1 to LPUART3 | LPUART1 | LPUART1 |
| USB | FS device | FS device | FS host or device | OTG FS | FS | FS | OTG FS | OTG FS |
| USB without a crystal | yes ("USB 2.0 full-speed crystal less solution", DS11912 p.1) | yes (DS11449 p.1) | HSI48 with clock recovery (DS14217 p.1) | HSI48 with clock recovery (DS13737 p.1) | bootloader clocks USB from HSI48 with CRS (AN2606 Rev 71, Table 221) | not read | HSI48 with clock recovery (DS11585 p.1) | HSI48 with clock recovery (DS12903 p.1) |
| ADC | 1 x 12-bit | 1 x 12-bit | 1 x 14-bit + 1 x 12-bit | 1 x 14-bit + 1 x 12-bit | 2 x 12-bit | ADC1 | 3 x 12-bit | 2 x 12-bit |
| DAC | 1 channel, 12-bit | 2 channels | 2 channels | 2 channels | 2 channels | DAC1 | 2 channels | 2 channels |
| VDD range | 1.71 to 3.6 V | 1.71 to 3.6 V | 1.71 to 3.6 V | 1.71 to 3.6 V | 1.71 to 3.6 V | not read | 1.71 to 3.6 V | 1.71 to 3.6 V |
| VDDUSB when USB is used | 3.0 to 3.6 V (DS11912 Table "General operating conditions") | same family rule | 3.0 to 3.6 V (DS14217) | same | 3.0 to 3.6 V (DS14830) | not read | not read | not read |
| Extra supply pin | none | none | VCAP, 4.7 uF typical | VCAP, 4.7 uF typical | VCAP, 4.7 uF typical | none in pin data | none | none |
| Wake-up pins on LQFP64 | 4: PA0, PC13, PA2, PC5 | same 4 | PA0 to PA7, PB1, PB2, PB5 to PB8, PB10, PB15, PC5, PC13 | same list | same list | PA0, PA1, PA2, PC5, PC13, PB15 | 4: PA0, PC13, PA2, PC5 | same 4 |
| Temperature codes in the order code | 6 = -40 to 85 C; 3 = -40 to 125 C | 6, 7 (105 C), 3 | 6; 3 | 6; 3 | 6 = -40 to 85 C; 7 = -40 to 105 C | not read | 6; 3 | 6; 3 |
| Flash endurance | 10 kcycles (DS11912 flash table) | not read | 100 kcycles (DS14217) | not read | 10 kcycles (DS14830) | not read | not read | not read |
| OTP area | UNVERIFIED (not in the datasheet text; the reference manual was not read) | UNVERIFIED | 512 bytes (DS14217 p.1) | 512 bytes (DS13737 p.1) | 512 bytes (DS14830 p.1) | not read | UNVERIFIED | UNVERIFIED |
| 96-bit unique ID | yes (DS11912 p.2) | yes | yes | yes | yes | not read | yes | yes |
| Datasheet | DS11912 Rev 7, Oct 2020 | DS11449 Rev 8, Jul 2024 | DS14217 Rev 4, Dec 2023 | DS13737 Rev 10, Jul 2024 | DS14830 Rev 2, Feb 2025 | not obtained | DS11585 Rev 19, Jun 2024 | DS12903 Rev 3, Mar 2021 |

The L4 datasheets list "5 wakeup pins" for the family; the LQFP64 pin data carries four of them (WKUP1, 2, 4, 5). STM32L452 has no USART/UART5; STM32U535 and STM32U385 have no USART2.

### Footprint compatibility among the candidates (the supply fallback)

Compared pad by pad from ST's pin data, LQFP64:

| Pad | STM32L452 / L433 / L496 / L4P5 | STM32U535 / U575 / U385 / U375 (LDO order codes) | STM32U575RITxQ (SMPS order code) |
|---|---|---|---|
| 30 | PB11 | VCAP | VSSSMPS |
| 28, 29, 31 | PB2, PB10, VSS | PB2, PB10, VSS | VLXSMPS, VDDSMPS, VDD11 |
| 48 | VDDUSB | VDDUSB | VDDUSB |
| 60 | PH3-BOOT0 (L476: dedicated BOOT0) | PH3-BOOT0 | PH3-BOOT0 |
| all other pads listed in section 2 | same port pin at the same pad | same | differs on pads 28 to 33 and 62 |

A board laid out for the LDO U5/U3 LQFP64 with a 4.7 uF capacitor on pad 30 presents that capacitor to PB11 if an L4 is fitted instead. The pad map is otherwise the same between the L4 and the U5/U3 LDO parts for every other pad (compared by script across all sixteen pin files; pads 12 and 13 differ in name only, VSSA/VREF- and VDDA/VREF+ against VSSA and VDDA; STM32L476 has a dedicated BOOT0 at pad 60; STM32U083 names pads 5, 6, 7 and 60 PF0, PF1, PF2-NRST and PF3). Alternate functions on a given pad are not always the same across families (for example pad 53 PC12 is UART5_TX on U5 and not on L452), and the firmware packages are different per family. The 48-pad UFQFPN parts follow the same pattern: pad 22 is PB11 on L452CxU and VCAP on U535CxU / U575CxU / U385CxU; pad 36 is VDDUSB on L452CxU and STM32U083CCU and VDD on the U5/U3 48-pad parts.

### I/O voltage rules (5 V tolerance)

| Rule | Value | Source |
|---|---|---|
| Input on FT (5 V-tolerant) pins, operating | the smaller of min(VDD, VDDA, VDDUSB) + 3.6 V and 5.5 V | DS11912 Rev 7, general operating conditions, VIN row and note 2; same form in DS14217 and DS14830 |
| Input on FT pins, absolute maximum | min(VDD, VDDA, VDDUSB) + 4.0 V | DS11912 Rev 7, Table 20 |
| Consequence with the MCU unpowered (VDD = 0) | the operating limit is 3.6 V and the absolute maximum is 4.0 V; a 5 V signal on a pin of an unpowered chip is outside both | arithmetic on the two rows above |
| Above VDD + 0.3 V | internal pull-up and pull-down must be off | DS11912 Rev 7, note 3 of the same table |
| TT pins (not 5 V-tolerant) on STM32L452 | PA3, PA4, PA5: maximum VDDIOx + 0.3 V | DS11912 Rev 7, pin table |
| USB pins PA11, PA12 | type FT_u, supplied from VDDUSB | DS11912 Rev 7, pin table and legend |

On Okapi every MCU line that reaches a screw terminal already passes a TXS0104 or TCA9406 whose A side is on 3V3_CORE_ISO (section 0.2), so no 5 V reaches an MCU pin today. On Margay J2 pins 3 to 6 reach MCU pins directly.

### Boot and programming

| Fact | Value | Source |
|---|---|---|
| Built-in bootloader interfaces, STM32L45x | USB DFU on PA11/PA12 (clocked from HSI48 with CRS, no crystal), USART1 PA9/PA10, USART2 PA2/PA3, USART3 PC10/PC11, I2C1 to I2C3, SPI | AN2606 Rev 71, section 78, Table 179 |
| Built-in bootloader interfaces, STM32U535/U575/U375/U385 | USB DFU on PA11/PA12 (HSI48 with CRS), USART1 PA9/PA10, USART3 PC10/PC11, I2C, SPI, FDCAN | AN2606 Rev 71, Tables 221, 227, 230 |
| Entry, STM32L45x (Pattern 16) | BOOT0 pin high at reset (with nBoot1 = 1, nSWBOOT0 = 1); or by option bits; or automatically when main flash is empty | AN2606 Rev 71, Table 2 |
| Entry, U5/U3 (Pattern 12) | BOOT0 pin high at reset with nSWBoot0 = 1; or option bits; or empty flash; TrustZone state changes the conditions | AN2606 Rev 71, Table 2 |
| DFU limit on L45x | "The DFU cannot be used to communicate with bootloader if the voltage scaling range 2 is selected" | AN2606 Rev 71, Table 179 |
| BOOT0 pin | shared with PH3 (pad 60 on LQFP64) | ST pin data |

A blank chip enumerates as a USB DFU device with no programmer attached ("main flash memory empty" in both patterns). This replaces the AVR's two-step process (ISP for the bootloader, then serial).

### Reference: the ATmega1284P it would replace

| Fact | Value | Source |
|---|---|---|
| Power-down current, WDT disabled, 3 V | 0.15 uA typical, 5 uA maximum | Microchip DS40002070B, section 28.1.8 "ATmega1284P DC characteristics" |
| Power-down current, WDT enabled, 3 V | 4.2 uA typical, 10 uA maximum | same |
| Front-page figure | "Power-down Mode: 0.1 uA" at 1 MHz, 1.8 V, 25 C | DS40002070B page 1 |
| RAM, flash, EEPROM | 16 KB, 128 KB, 4 KB | README statements and the Margay README's "bytes 4088 to 4095" |
| Digi-Key, ATMEGA1284P-MUR | "not normally stocked", lead time 28 weeks, Active, reel price $7.007 at 4,000 | digikey.com search page, 2026-11-25 |
| Digi-Key, ATMEGA1284-MUR (no P) | 6,253 in stock, $6.44 | same page, listed as a parametric equivalent |

## 1d. Digi-Key figures, second batch (2026-11-25, WebFetch of each page)

| Part | Digi-Key number | In stock | Status | Lead time | Price at 1 | Price at 100 | Package | Source page |
|---|---|---|---|---|---|---|---|---|
| STM32L433RCT6 | 497-16582-ND | 0 ("in-stock date unavailable due to product's market conditions") | Active | 52 weeks | $7.04 | $4.52040 | 64-LQFP 10 x 10 | detail/stmicroelectronics/STM32L433RCT6/6132753 |
| STM32U575CIU6 | 497-STM32U575CIU6-ND | not shown | Active | 30 weeks | $11.39 | $7.54010 | 48-UFQFPN 7 x 7 | detail/stmicroelectronics/STM32U575CIU6/18085684 |
| STM32U535CEU6 | 497-STM32U535CEU6-ND | 1,354 | Active | 30 weeks | $8.05 | $5.21660 | 48-UFQFPN 7 x 7 | detail/stmicroelectronics/STM32U535CEU6/21348967 |
| STM32U385CGU6 | 497-STM32U385CGU6-ND | 0 (1,560 expected 30-Dec-2026) | Active | 30 weeks | $7.56 | $4.88070 | 48-UFQFPN 7 x 7 | detail/stmicroelectronics/STM32U385CGU6/26254366 |
| STM32L476RGT6 | 497-15877-ND | 2,178 | Active | 52 weeks | $13.12 | $8.72920 | 64-LQFP 10 x 10 | detail/stmicroelectronics/STM32L476RGT6/5344353 |
| STM32L496RGT6 | 497-17101-ND | 95 | Active | 52 weeks | $13.53 | $9.01340 | 64-LQFP 10 x 10 | detail/stmicroelectronics/STM32L496RGT6/6691395 |
| ATMEGA1284P-MUR | ATMEGA1284P-MURCT-ND | "not normally stocked" | Active | 28 weeks | not shown | $7.007 at 4,000 (reel) | 44-VQFN | result?keywords=ATMEGA1284P-MUR |
| FT231XQ-R | not shown | not shown on this page (issue #76 records 0 on 2026-11-11) | not shown | not shown | $2.34 | not shown | 20-QFN | result?keywords=FT231XQ-R |
| MCP23018T-E/MJ | MCP23018T-E/MJCT-ND | 7,375 | Active | 20 weeks | $2.04 | $1.62180 | 24-QFN | result?keywords=MCP23018T-E/MJ |
| ECS-80-12-30-JGN-TR | 50-ECS-80-12-30-JGN-CT-ND | 11,807 | Active | not shown | $0.78 | $0.58560 | 5 x 3.2 mm | result?keywords=ECS-80-12-30-JGN-TR |
| USBLC6-2SC6 | not shown | not shown | not shown | not shown | $0.54 | not shown | SOT-23-6 | result?keywords=USBLC6-2SC6 |
| 67997-206HLF (ISP header) | 609-3234-ND | 69,004 | Active | 99 weeks | $0.56 | $0.48 at 10 | 2 x 3 header | result?keywords=67997-206HLF |
| MCP4726A2T-E/CH | MCP4726A2T-E/CHCT-ND | 2,947 | Active | not shown | $1.27 | $1.0712 at 25 | SOT-23-6 | result?keywords=MCP4726A2T-E/CH |
| ADS1115IDGSR | 296-38849-1-ND | 30,119 | Active | not shown | $5.59 | $3.5676 | 10-VSSOP | result?keywords=ADS1115IDGSR |

## 1e. Supply, lifecycle and second sources (as found)

| Item | Finding | Source |
|---|---|---|
| Digi-Key stock, STM32 64-LQFP candidates, 2026-11-25 | 0 in stock: STM32L452RET6, STM32L433RCT6, STM32U385RGT6 (960 expected 16-Dec-2026), STM32U535RET6 (1 expected 06-Jan-2027), STM32U083RCT6 (160 expected 15-Dec-2026). In stock: STM32L476RGT6 2,178; STM32L496RGT6 95. Not shown on the fetched page: STM32U575RIT6 | section 1a, 1d |
| Digi-Key stock, 48-UFQFPN candidates, 2026-11-25 | STM32U535CEU6 1,354 in stock; STM32U385CGU6 0 (1,560 expected 30-Dec-2026); STM32L452CEU6 and STM32U575CIU6 not shown | section 1d |
| Manufacturer standard lead time shown by Digi-Key | 52 weeks on every 64-LQFP part checked; 30 weeks on STM32U575CIU6, STM32U535CEU6, STM32U385CGU6; 52 weeks on STM32L452CEU6. ATMEGA1284P-MUR: 28 weeks, "not normally stocked" | sections 1a, 1d |
| Status | every STM32 part checked is "Active" at Digi-Key | sections 1a, 1d |
| ST longevity program | ST states a 10-year longevity commitment for STM32, renewed annually, with a per-part date on its longevity page (by search summary of community.st.com posts; ST's own page was not reachable). The dates for these specific parts are UNVERIFIED | WebSearch 2026-11-25; community.st.com/t5/stm32-mcus/how-to-check-stm32-part-numbers-longevity/ta-p/863108 |
| 2026 market | trade and broker articles report 52-week lead times on selected ST families in 2026 and ST price increases effective 26 April 2026; the articles disagree with each other on ranges (one gives 8 to 12 weeks for mainstream STM32F0/F1). No primary ST statement was found | WebSearch 2026-11-25 (icallin.com, supplyics, circuitdigest, findchips blog); treat as indicative |
| 2021 shortage | not researched in this session beyond the above. UNVERIFIED | – |
| Second source from another maker | none found that fits these footprints with a comparable core. GigaDevice's GD32L233/L235 are Cortex-M23 parts (no FPU) with 16 to 32 KB and 24 KB of SRAM by search summary of gigadevice.com; they do not meet the stated RAM and floating-point needs. Geehy/APM32 low-power parts: nothing found. This search was one query, not exhaustive | WebSearch 2026-11-25 |
| Fallback inside ST | the L4 and U5/U3 LDO parts share the LQFP64 pad map except pad 30, and the UFQFPN48 pad map except pads 22 and 36 (section 1c, verified by script on all sixteen pin files). The firmware is not shared between families | ST pin data |
| Sourcing rule 1 (two sources assembled in different countries) | not met by any single STM32 order code as far as found; ST's assembly sites for these parts were not checked. UNVERIFIED | – |
| Sourcing rule 3 (-40 C) | met by every candidate: suffix 6 is -40 to 85 C | datasheet ordering tables |

## 2. Pin budget

### 2.1 Okapi on a 64-pad part (STM32U535RET6, checked also against STM32L452RET6, STM32U385RGT6 and STM32U575RIT6)

Each row was checked by script (`stm32-hw/assign.py` in the scratch directory) against ST's pin data: the pin exists at that pad and carries the named alternate function on all four parts, except where the last column says otherwise. This is one workable assignment, not an optimized one.

| Okapi net | STM32 pin | LQFP64 pad | Function used | Note |
|---|---|---|---|---|
| USB D- | PA11 | 44 | USB DM | replaces the FT231X |
| USB D+ | PA12 | 45 | USB DP | – |
| SWDIO | PA13 | 46 | debug | new |
| SWCLK | PA14 | 49 | debug | new |
| BOOT0 | PH3 | 60 | boot select | new; pull-down and a button or pad |
| TX (telemetry sockets) | PA9 | 42 | USART1_TX | USART1 on PA9/PA10 is also a ROM-bootloader port (AN2606) |
| RX (telemetry sockets) | PA10 | 43 | USART1_RX | – |
| TX_EXT (PRIME terminal) | PC10 | 51 | USART3_TX | – |
| RX_EXT (PRIME terminal) | PC11 | 52 | USART3_RX | – |
| TX_EXT (SEC terminal, own UART) | PA0 | 14 | UART4_TX | today PRIME and SEC share one UART |
| RX_EXT (SEC terminal, own UART) | PA1 | 15 | UART4_RX | – |
| SCL | PB6 | 58 | I2C1_SCL | – |
| SDA | PB7 | 59 | I2C1_SDA | – |
| SDA_CTRL | PA3 | 17 | GPIO | PA3 is a TT (3.3 V only) pin on L452 |
| SCK | PA5 | 21 | SPI1_SCK | – |
| MISO | PA6 | 22 | SPI1_MISO | – |
| MOSI | PA7 | 23 | SPI1_MOSI | – |
| SD_CS | PB0 | 26 | GPIO | – |
| CS_EXT | PB1 | 27 | GPIO | – |
| SD_CD | PD2 | 54 | GPIO | – |
| RTC_INT | PC13 | 2 | WKUP2 | wakes from Standby and Shutdown |
| LOG_INT | PC5 | 25 | WKUP5 | wakes from Standby and Shutdown |
| GLOBAL_INT | PA2 | 16 | WKUP4 | wakes from Standby and Shutdown |
| PARTICLE_RTS | PA8 | 41 | GPIO | – |
| PARTICLE_CTS | PB10 | 29 | GPIO | – |
| PARTICLE_GPIO | PB2 | 28 | GPIO | – |
| LED1 | PC6 | 37 | TIM3_CH1 | PWM available |
| LED2 | PC7 | 38 | TIM3_CH2 | – |
| LED3 | PC8 | 39 | TIM3_CH3 | – |
| ALIVE_LED | PC9 | 40 | TIM3_CH4 | – |
| ~LED_EN | PA15 | 50 | GPIO | – |
| C0 | PB4 | 56 | GPIO | – |
| C1 | PB5 | 57 | GPIO | – |
| EN_BUS_SEC | PB8 | 61 | GPIO | – |
| EN_BUS_PRIME | PB9 | 62 | GPIO | – |
| GPIO_0 | PB12 | 33 | GPIO | – |
| GPIO_1 | PB13 | 34 | GPIO | – |
| GPIO_2 | PB14 | 35 | TIM15_CH1 | – |
| GPIO_3 | PB15 | 36 | TIM15_CH2 | – |
| ADC_0 (optional) | PC0 | 8 | ADC1_IN1 | only if the on-chip ADC takes the ADS1115's place |
| ADC_1 (optional) | PC1 | 9 | ADC1_IN2 | – |
| ADC_2 (optional) | PC2 | 10 | ADC1_IN3 | not listed as ADC1_IN3 on STM32U385 in the pin data |
| ADC_3 (optional) | PC3 | 11 | ADC1_IN4 | not listed as ADC1_IN4 on STM32U385 in the pin data |
| DAC_OUT (optional) | PA4 | 20 | DAC1_OUT1 | only if the on-chip DAC takes the MCP4726's place |

Left over after this assignment (script output): PB3, PC4, PC12, PC14, PC15, PH0, PH1 on the U5/U3 parts (7 pins), and PB11 as an eighth on the L4 parts. PC14/PC15 are free only with no 32 kHz crystal, PH0/PH1 only with no HSE crystal, and PB3 only if SWO trace is not wanted.

The four L4 wake-up pins on LQFP64 (PA0, PC13, PA2, PC5) are all consumed here: three by wake sources and PA0 by UART4. The U5/U3 parts have about twenty wake-up pins and no such squeeze.

### 2.2 What the MCP23018 would still be needed for

Counted from section 0.2: the expander carries 15 lines today (16 with the planned PARTICLE_PG). The 64-pad assignment above leaves 7 or 8 pins, or 12 or 13 if the five optional analog pins are not used for analog. A 64-pad STM32 therefore cannot absorb the whole expander while also giving the SEC terminal its own UART. The options, as counted:

| Option | Expander | Consequence |
|---|---|---|
| Keep the MCP23018 | stays | no change to that part of the schematic; 7 or 8 spare MCU pins |
| Move the 7 or 8 most time-critical or most-read lines to the MCU | stays, half used | firmware reads fewer lines over I2C |
| 100-pad part (for example STM32U575VIT6, $13.01 at 1 at Digi-Key, stock not shown) | removed (saves $2.04 at 1) | 14 x 14 mm body; "up to 82 I/Os" on the 100-pad packages per the datasheets; pin assignment not worked here |

PARTICLE_EN is an open-drain line on the expander today (README, "The 66-minute timer"); an STM32 GPIO can be configured open-drain, so that line does not by itself require the expander.

### 2.3 Could on-chip peripherals absorb existing parts (Okapi)

| Existing part | On-chip candidate | Facts that bear on it |
|---|---|---|
| MCP4726 DAC (U30), 12-bit, on 5V_AUX, reference D6 LM4040 2.5 V shared with terminal J2 pin 2 | DAC1 (12-bit; 1 channel on L452, 2 on the others) | The on-chip DAC's reference is VREF+, which on LQFP64 is the same pad as VDDA (pad 13, "VDDA/VREF+" in the pin data). The datasheets state that where VREF+ is double-bonded with VDDA the internal reference buffer is not available (DS14830 section 3 text; DS11912 line "double-bonded"). The output would then be ratiometric to the 3.3 V core rail and limited to it, where today it is referred to a 2.5 V shunt reference. DAC pins PA4/PA5 are TT (not 5 V-tolerant) on L452 and go to a screw terminal (J1 pin 7) |
| ADS1115 (U33), 16-bit delta-sigma with programmable gain, on 5V_AUX, four inputs straight from terminals | ADC1 (12-bit on L4 and U3, 14-bit on U5; hardware oversampling) | Different class of converter. Input range is 0 to VDDA (3.3 V) against the ADS1115's 5 V supply range. Inputs would connect terminals directly to MCU analog pins. Costs $5.59 at 1, the most expensive of the parts considered |
| 8 MHz crystal (XTAL1, C40, C41) | internal oscillators | USB runs without a crystal on every candidate (HSI48 with clock recovery from the host). UART baud accuracy from internal RC: HSI16 "factory-trimmed RC (+/-1 %)" on the datasheet front pages; the over-temperature figure was not read. UNVERIFIED over -40 to 85 C |
| 32 kHz crystal | not needed | the DS3231M keeps time and wakes the MCU; its 32KHZ output pin is unconnected today and could feed the MCU's LSE input in bypass mode if a trimmed MSI were wanted (datasheets: MSI "auto-trimmed by LSE (better than +/-0.25 %)") |
| FT231X (U23) and its parts | on-chip USB | removed: U23, R38, R40, R36, R39, C25, C39 (the DTR reset capacitor) and the two CBUS activity LEDs' drive. The activity LEDs would need MCU pins or be dropped |
| AVR ISP header (ISP1) | SWD | removed; replaced by a SWD connection |
| FRAM (U35) | – | unchanged; also a possible home for the 32-byte Page 0 |
| U24 analog switch on SDA and SDA_CTRL | a second I2C peripheral (I2C2 exists on all candidates) | possible in principle; today SCL is common to both buses and only SDA is switched, so this is a redesign of the bus split, not a pin swap. Not worked here |

### 2.4 Margay on a 48-pad part (UFQFPN48, 7 x 7 mm, the same body size as today's QFN-44)

| Count | Value | Source |
|---|---|---|
| Lines used on the 1284P today | 28 | section 0.3 |
| Added by the change | USB 2, SWD 2, BOOT0 1 = 5 | – |
| Total | 33 | – |
| I/O on STM32L452CEU6 | 38 | ST pin data |
| I/O on STM32U535CEU6 and STM32U575CIU6 | 37 | ST pin data; Digi-Key agrees for both |
| I/O on STM32U385CGU6 | 37 in ST pin data; the datasheet's table gives "37/33" for legacy/SMPS UFQFPN48; Digi-Key lists 33 for STM32U385CGU6 | sources disagree; the non-Q order code should be the 37-I/O "legacy" package |
| UARTs on the 48-pad parts | L452C: USART1 to 3, UART4, LPUART1; U535C and U385C: USART1, USART3, UART4, LPUART1; U575C: USART1 to 3, UART4, LPUART1 | ST pin data |

The Margay functions map the same way as Okapi's: USB on PA11/PA12, SWD on PA13/PA14, UART to J2 on any of the UARTs, I2C1 on PB6/PB7, SPI1 on PA5 to PA7 for the SD card, RTC_INT on PC13 (WKUP2), LOG_INT on PA2 (WKUP4) and WD_WAKE on PA0 (WKUP1); the 48-pad L4 parts have three wake-up pins (PA0, PC13, PA2), which is exactly the three Margay needs. ADC_EXT_A0, BAT_SENSE and VREF go to three ADC channels, and GPIO_EXT_D0 to a timer pin. A pad-by-pad table was not produced for Margay.

Margay specifics found in the netlist:

1. **The FT231X's 3.3 V output powers the core on USB.** Net 3V3_FTDI (U2 pin 10, 3V3OUT) connects through Q2 (P-FET, gate pulled by Q3 from VUSB) to the 3V3 rail, and to comparator U10's input, whose output enables power mux U9. U6 (TPS79733) takes its input from VBAT+ only. With the FT231X removed, something else must make 3.3 V from VBUS for USB-only operation and must feed U10. This is one added regulator, or a rework of that power path.
2. **J2 pins 3 to 6 go straight to MCU pins.** On an STM32 these should be FT (5 V-tolerant) pins or carry series protection; the ADC input pin must be an analog-capable pin, and analog-capable TT pins are limited to VDD + 0.3 V.
3. **The MCP3421 (U14) 18-bit ADC and MAX6070 1.8 V reference (U13) stay.** The on-chip ADC replaces only the 1284P's own ADC channels (ADC_EXT_A0, BAT_SENSE, VREF sense).
4. **On the 48-pad U5/U3 parts pad 36 is VDD, not VDDUSB**, so the USB transceiver runs from VDD, which must then be 3.0 to 3.6 V. Margay's 3.3 V rail meets that.

## 3. Schematic changes (both boards unless marked)

### Removed

| Part | Okapi ref | Margay ref | Note |
|---|---|---|---|
| ATmega1284P-MUR | IC1 | U1 | – |
| FT231XQ-R | U23 | U2 | zero stock at Digi-Key on 2026-11-11 (issue #76) |
| FT231X support parts | R38, R40, R36, R39, C25, C39 | R7, R9, R5, R8, C9, C1's DTR role | series resistors on D+/D- (R34, R35 / R3, R4) and the 47 pF-class capacitors C23, C24 / C7, C8 may also go; ST's USB note does not call for them on FS device ports (AN4879 Rev 12; exact wording on series resistors not read) |
| 8 MHz crystal and load capacitors | XTAL1, C40, C41 | XTAL1, C2, C3 | if UART accuracy from the internal oscillator is accepted |
| AVR ISP header | ISP1 | ISP1 | 2 x 3 through-hole header |

### Added

| Part | Purpose | Detail and source |
|---|---|---|
| STM32 | the core | section 1 |
| USB ESD array on D+/D- near the connector | protection the board lacks today (Okapi's D+ net holds only C24, J10 and R35) | ST names USBLC6-2SC6 (SOT-23-6) with ESDA7P60-1U1M on VBUS for USB FS (AN4879 Rev 12, Table 11). USBLC6-2SC6 is $0.54 at Digi-Key; its temperature range and stock were not shown on the page fetched (UNVERIFIED). Issue #19 already asks for ESD on Okapi's USB2 |
| VBUS detect divider to a GPIO | so the firmware knows a cable is present and no 5 V reaches a pin | AN4879 Rev 12 section 2.6: self-powered devices must sense VBUS; keep the pin below 4 V with a divider |
| VCAP capacitor, 4.7 uF (U5/U3 only) | internal regulator output | DS14217, DS13737, DS14830 power sections. Its required ESR and tolerance are in the datasheets and were not transcribed |
| Decoupling: 100 nF per VDD pad, bulk, VDDA and VDDUSB filtering | supply | LQFP64 has VDD at pads 19, 32, 64, VDDA at 13, VDDUSB at 48, VBAT at 1 (pin data). ST's recommended values were not transcribed (UNVERIFIED); the boards' existing 3V3_CORE capacitors (Okapi C18, C35, C42, C50) cover part of it |
| NRST capacitor (100 nF class) | reset filter | the existing RST net (reset button, R52 pull-up, Q4 on Okapi; TPL5010 RSTN on Margay) carries over; the STM32 has an internal reset pull-up (value not transcribed, UNVERIFIED). Okapi's U41 ~RESET shares the net |
| BOOT0 pull-down and a button or solder pad | entry to the ROM bootloader (USB DFU) | AN2606 Rev 71 patterns 12 and 16. An empty chip enters the bootloader by itself. Entry can also be requested by option bits, with no button |
| SWD connection | debug and recovery | choices: (a) a pads-only footprint for a spring-pin cable (no part on the BoM), (b) a 2 x 5 1.27 mm header, (c) a 4-pad row (SWDIO, SWCLK, NRST, GND plus 3V3). None priced here |
| 3.3 V regulator from VBUS (Margay only) | replaces the FT231X's 3V3OUT in the USB power path | section 2.4 item 1 |
| Identity storage (optional part) | the 32-byte Page 0 | see below |

### Changed

| Item | Change |
|---|---|
| USB-C connector | D+/D- go to the MCU; CC resistors stay. On Okapi, VBUS (through F1) stays as today |
| UART wiring (Okapi) | the telemetry sockets get USART1 to themselves; the console moves to USB CDC; PRIME and SEC can have separate UARTs. This is option 6 of issue #79 and removes the shared-line problem that issue describes |
| VDDA / analog reference | AVR's AVCC and AREF pads (tied to 3V3_CORE today) become VDDA/VREF+ on one pad. If the on-chip ADC or DAC is used for sensor signals, VDDA wants filtering from VDD (values not transcribed) |
| Core regulator | TPS79733 stays. TI lists it at 50 mA with 1.2 uA quiescent current (ti.com/product/TPS797, fetched 2026-11-25); the v0.8 plan's "about 10 mA, from memory" is superseded by this. STM32L452 run current is 8.45 mA typical at 80 MHz and 1.50 mA at 16 MHz, 25 C (DS11912 Rev 7, Table 27), plus 2.3 (unit not captured; from the peripheral-current table) for the USB clock domain. The total with USB active against the 50 mA rating was not summed with other loads on 3V3_CORE |
| Back-powering into the MCU | with the STM32 unpowered, any pin held above 3.6 V is out of range (section 1c). Okapi: sensor terminals are isolated by translators, and the planned translator on the Particle lines (issue #62) covers the telemetry side. VBUS must reach the MCU only through the detect divider |
| Okapi level shifters, power switches, sensors, RTC, SD buffer, charger | no change required by the MCU swap |

### Identity storage for the 32-byte Page 0

| Option | Facts | Trade |
|---|---|---|
| A flash page | no part. Endurance 10 kcycles on L452 and U385, 100 kcycles on U535 (datasheets). Erased by a full-chip erase or a careless firmware load unless protected | identity can be lost on reflash; needs a reserved page and write-protection discipline |
| OTP bytes | no part. 512 bytes on U5 and U3 (datasheets, page 1). L4: UNVERIFIED here. Written once per byte, survives chip erase | cannot be corrected or reassigned; 32 bytes fit sixteen times in 512 only if never rewritten in place |
| Small I2C EEPROM | one part (price not fetched). Independent of the MCU and of firmware loads, as the AVR's EEPROM is today | adds a part and an address on the bus |
| FRAM U35 (Okapi only) | already on the board at 0x50, MB85RC512T | no added part; identity shares a device with data |
| 96-bit unique ID | factory-programmed in every candidate (datasheets). It identifies the chip, not the board type or the operator's group and unit numbers | can supplement but does not replace Page 0's fields |

## 4. Assembly

| Item | Finding | Source |
|---|---|---|
| Today's MCU package | 44-pad VQFN, 7 x 7 mm, 0.5 mm pitch, exposed pad, no leads, on both boards | section 0.1 |
| LQFP64 | 10 x 10 mm body, 0.5 mm pitch, gull-wing leads, no exposed pad. Lead span about 12 x 12 mm (standard for this package; the mechanical table was not transcribed, UNVERIFIED) | datasheet package names |
| UFQFPN48 | 7 x 7 mm, 0.5 mm pitch, exposed pad, no leads: the same class of joint as today's part | datasheet package names |
| Pitch | unchanged at 0.5 mm in either case | – |
| Hand assembly | a leaded 0.5 mm LQFP can be soldered with an iron and inspected by eye; today's QFN needs hot air or reflow and its joints sit under the body. For hand builds the LQFP is the easier of the two, at the cost of area. This is general practice, not a measurement | assessment-grade statement |
| Single-sided placement (Okapi) | all changes are top-side parts; removing the through-hole ISP header frees the bottom side under it | board file: ISP1 is through-hole |
| Programming at build | an empty STM32 enumerates over USB (DFU) with no programmer; the AVR needs an ISP programmer and the header for its bootloader | AN2606; Project-Okapi README "Installing the bootloader" |
| Approximate footprint area, MCU only | QFN-44 49 mm2; UFQFPN48 49 mm2; LQFP64 body 100 mm2, about 144 mm2 over the leads | arithmetic on package sizes |
| Area freed | FT231X QFN-20 (4 x 4 mm body) and its passives; crystal 5 x 3.2 mm and two capacitors; the 2 x 3 header | BoM footprints |

## 5. What the change buys and costs, per board

BoM arithmetic (Digi-Key, 2026-11-25; prices at quantity 1 except the ATmega1284P-MUR, whose only listed price was $7.007 at a 4,000 reel, so the comparison mixes price breaks and understates the AVR's cost at low quantity):

| Line | Amount |
|---|---|
| Removed: ATMEGA1284P-MUR + FT231XQ-R + crystal + ISP header | $7.007 + $2.34 + $0.78 + $0.56 = $10.687 |
| Added with STM32U535RET6 ($8.49) + USBLC6-2SC6 ($0.54) | $9.03, net -$1.66 |
| Added with STM32L452RET6 ($8.79) + USBLC6-2SC6 | $9.33, net -$1.36 |
| Added with STM32U385RGT6 ($8.00) + USBLC6-2SC6 | $8.54, net -$2.15 |
| Added with STM32L476RGT6 ($13.12, the 64-LQFP L4 in stock) + USBLC6-2SC6 | $13.66, net +$2.97 |
| Added with STM32U535CEU6 ($8.05, 48-UFQFPN, in stock) + USBLC6-2SC6 | $8.59, net -$2.10 |
| If the MCP4726 and ADS1115 were also dropped (Okapi) | a further -$6.86 |
| If the MCP23018 were also dropped (needs a 100-pad part) | a further -$2.04, against a dearer MCU |
| Not counted | passives, the VCAP capacitor, SWD connector if a header is chosen, Margay's added 3.3 V regulator, an identity EEPROM if chosen |

Sleep current at board level (arithmetic on datasheet typical values at 25 C; not measured):

| Board | Today (README) | MCU today | MCU after, by mode | Board after, by subtraction and addition |
|---|---|---|---|---|
| Margay | 1.68 uA (v2.2 figure) | 0.15 uA typ power-down | L452 Standby 0.125 uA; U385 Standby 0.41 uA; U535 Standby 0.59 uA; L452 Stop 2 2.05 uA; U535 Stop 3 on LDO 4.60 uA | 1.655; 1.94; 2.12; 3.58; 6.13 uA |
| Okapi | 80 uA primary, 4 uA backup | 0.15 uA typ | same modes | on primary power the MCU term is small beside 80 uA in every mode; on backup power (4 uA) Stop 2 on L452 would add about half again and Standby would not change it |

At 85 C the STM32 figures rise steeply (L452 Stop 2 19.5 uA typ, Standby 1.65 uA typ; U535 Standby 4.49 uA typ). The AVR table read here gives only 25 C typical and a 5 uA maximum. No datasheet read here gives a -40 C column.

Standby and Shutdown do not keep main RAM; the program restarts from reset on each wake, with the wake source and the backup registers readable. On L4, Stop 2 keeps all RAM. On U5/U3 the low Stop figures need the SMPS order codes and an inductor.

### Okapi

Pluses:
1. Three or more hardware UARTs: USB console, telemetry and the terminals stop sharing lines (the problem in issue #79); PRIME and SEC can each have a UART.
2. Native USB removes the FT231X, which is single-source with zero Digi-Key stock and an unsettled owner (issue #76).
3. RAM rises from 16 KB to 64 to 786 KB depending on part; hardware floating point on all candidates except the STM32U0.
4. A blank board is programmable over USB with no programmer; SWD gives a debugger, which the AVR setup lacks.
5. Removes the crystal, two load capacitors, the ISP header, and the FT231X's passives.
6. BoM about level to about $2 lower at these price breaks, more if analog parts are absorbed.
7. Seven or eight spare pins on a 64-pad part, against none today.
8. A family of footprint-compatible ST parts in two generations (L4, U5/U3) on one LQFP64 land pattern.
9. 5 V-tolerant inputs while powered (AVR inputs are limited to VCC + 0.5 V; that AVR figure is from memory, UNVERIFIED).
10. The telemetry module's serial reprogramming path survives in a different form: USART1 on PA9/PA10 is a ROM-bootloader port, so a module holding BOOT0 and reset could load firmware (protocol differs from STK500; the module needs a BOOT0 line it does not have today).

Minuses:
1. Supply today: five of the seven 64-LQFP parts checked show zero Digi-Key stock and all show 52 weeks. The 1284P-MUR is itself "not normally stocked" at 28 weeks.
2. No second maker for the footprint was found; the fallback is other ST families with different firmware packages.
3. LQFP64 takes about three times the MCU area of today's QFN-44 (144 against 49 mm2 over the leads).
4. The MCP23018 stays unless a 100-pad part is used.
5. Sleep current at the chip is not lower than the AVR's in any mode read here; it is equal-class in Standby/Shutdown (which restart the program) and higher in Stop 2 (which keeps RAM). The U5/U3 headline Stop figures need SMPS order codes, an inductor and four pins.
6. Absorbing the DAC or the ADS1115 changes what the terminals offer (reference, range, resolution, protection); keeping them costs nothing new.
7. A second architecture in the workspace: NW-Sim is built on simavr and NW-Provision on avrdude (issue #79, option 6). That is a software cost, noted here because it follows from the hardware choice.
8. New failure surfaces: USB ESD and VBUS handling move onto the MCU; pins of an unpowered STM32 must not see more than 3.6 V.
9. Okapi v0.8 is already a large change set (issue #67); this would be drawn on top of it or instead of parts of it (issues #62, #76, #79 all touch the same lines).
10. The identity bytes lose their home (AVR EEPROM) and need a decision.

### Margay

Pluses:
1. UFQFPN48 has the same 7 x 7 mm body as today's QFN-44, and the FT231X, crystal and ISP header go: net board area is freed on a board whose outline is fixed.
2. STM32U535CEU6 was in stock at Digi-Key (1,354) on 2026-11-25 with a 30-week lead time.
3. FT231X removed (same supply reasons as Okapi; Project-Margay issue #76 per the Okapi issue text).
4. RAM and floating point as for Okapi; more UARTs than the one terminal needs.
5. Programming over USB with no ISP programmer suits builds by university labs and small assembly houses.
6. BoM about $2 lower at these price breaks before the added regulator.
7. With L4 Standby the board-level sleep figure is unchanged by arithmetic (1.655 against 1.68 uA).

Minuses:
1. The FT231X's 3.3 V output is part of Margay's USB power path (Q2, U10, U9); removing the chip needs a new 3.3 V source from VBUS and a re-check of that path. This is the largest Margay-specific change found.
2. No ease-of-assembly gain: the 48-pad part is a no-lead 0.5 mm QFN like today's. An LQFP48 (7 x 7 mm body, about 9 x 9 mm over leads, UNVERIFIED) would be easier to hand-solder and larger.
3. Sleep current is Margay's headline figure (1.68 uA). Any mode that keeps RAM raises it: L452 Stop 2 gives 3.58 uA by arithmetic, U535 Stop 3 on LDO 6.13 uA. Only Standby/Shutdown hold the figure, and those restart the program on each wake.
4. Terminal pins J2-3 to J2-6 connect directly to the MCU; pin choice (FT against TT) and unpowered-input limits need care that the Okapi's translators make unnecessary there.
5. Margay v3 hardware is in release candidates with 50 boards built (workspace memory note); this would be a new board generation, not a revision.
6. The 48-pad L4 has exactly three wake-up pins and Margay uses three wake sources: no margin on L4 (ample on U5/U3).
7. Supply and second-source minuses as for Okapi.
8. On-chip ADC does not replace the MCP3421; the analog chain stays as is.

## Assessment

This section is judgment; everything above is measurement or citation.

1. The hardware change is feasible on both boards with catalog parts, and the schematic work at the core is modest: the MCU, an ESD array, a VBUS divider, BOOT0 and SWD provisions, and (on U5/U3) one capacitor, against the removal of the FT231X, crystal and ISP header. The pin budget closes on a 64-pad part for Okapi with the expander kept, and on a 48-pad part for Margay.
2. The two reasons that carry weight on the hardware side are the UART count (which resolves issue #79 outright) and the removal of the FT231X (issue #76). RAM and floating point are real but are software-side benefits.
3. The low-power case is not a reason to change. At the chip, the AVR in power-down is as good as or better than any STM32 mode read here; an STM32 matches it only in Standby or Shutdown, where the program restarts on each wake. For Okapi this hardly matters (80 uA board). For Margay it decides the family: an L4 (Stop 2 about 1 to 2 uA with RAM kept, Standby about 0.1 uA) fits Margay's figure better than a U5 or U3 on LDO, and the U5/U3 SMPS variants add an inductor to a board with no room to spare.
4. Supply cuts both ways. STM32 stock at Digi-Key on the day was poor for 64-LQFP and lead times were 52 weeks; the 1284P-MUR is also not stocked and the FT231X is at zero. Neither path meets the two-source rule today. Designing the land pattern so that L4 and U5/U3 parts both fit (a capacitor footprint on pad 30 / pad 22) is the cheapest hedge available, with the cost that firmware must then exist for whichever family is fitted.
5. If the change were made, the order of least regret on the hardware side looks like Okapi first (it has the UART problem, the area, the translators, and a v0.8 redraw already open), and Margay only after its USB power path has been redrawn on paper, since that, not the MCU, is where Margay's risk sits.
6. I would not absorb the ADS1115 or the MCP4726 into the MCU on a first pass: the saving is $6.86 and it changes the sensor interface the README promises.

## UNVERIFIED and not checked

1. ST longevity dates for each candidate (ST's page unreachable; search summary only).
2. STM32U083 datasheet values (file could not be opened): VDD range, low-power currents, temperature codes, USB clocking.
3. STM32L4 OTP size (reference manual not read).
4. Current revision of DS11912 (STM32L452); Rev 7 of October 2020 was the copy read. DS12903 Rev 3 (2021) likewise may not be current.
5. Digi-Key stock for STM32U575RIT6, STM32U575CIU6, STM32L452CEU6, STM32U575VIT6, FT231XQ-R, USBLC6-2SC6 (not shown on the pages fetched); Digi-Key numbers for several parts marked "not captured".
6. USBLC6-2SC6 temperature rating and an automotive-grade alternative; ESDA7P60-1U1M price and stock.
7. ST's recommended decoupling values, VCAP capacitor ESR limits, NRST pull-up value, VDDA filter.
8. HSI16 accuracy over -40 to 85 C (bears on dropping the crystal for UART use); HSI48/CRS behavior at -40 C.
9. Low-power currents at -40 C: no table read gives them.
10. LQFP64 and LQFP48 lead-span dimensions; land patterns.
11. The 2021 shortage history; ST assembly sites and countries; any second source beyond one search.
12. AVR input-voltage limit (VCC + 0.5 V) quoted from memory.
13. The unit of the "USB FS clock domain 2.3" figure in DS11912's peripheral-current table (the table's header was not read; these tables are normally in uA/MHz).
14. Whether series resistors on D+/D- are required on these parts (AN4879's wording not read).
15. No measurement was made on any board; sleep figures are arithmetic on datasheet typicals and README statements.
16. Margay pad-by-pad assignment, and any 100-pad Okapi assignment, were not produced.
17. Prices are single fetches on 2026-11-25 through a page summarizer; each should be re-read on the live page before use.
