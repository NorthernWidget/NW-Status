STATUS: COMPLETE

# Sources log: STM32 hardware study (2026-11-25)

Every source checked, dead ends included. One line per source.

| # | Source | What it was checked for | Result |
|---|---|---|---|
| 1 | `Project-Okapi/Hardware/KiCAD-10import/Okapi.kicad_sch` at 8e5b954, netlist exported to scratch `stm32-hw/okapi.net` | every IC1 pin, expander, USB, RTC, level shifters | used; section 0.2 |
| 2 | `Project-Okapi/Hardware/KiCAD-10import/Okapi.kicad_pcb` | IC1 footprint pitch, parts per side | used; IC1 is 0.5 mm QFN (MLF44-TH), 242 top / 8 bottom |
| 3 | `Project-Okapi/Production/Okapi_BoM_0v7_2026-11-13.csv` | order codes of IC1, U23, XTAL1, U41, U30, U33, RTC1, ISP1 | used |
| 4 | `Project-Okapi/README.md` | features, sleep current, identity scheme | used |
| 5 | `Project-Margay/Hardware/KiCAD/Margay.kicad_sch` at 74eb104 (KiCAD-v10 holds only a .kicad_prl and backups; `Hardware/KiCAD` is the current one), netlist to scratch `stm32-hw/margay.net` | every U1 pin | used; section 0.3 |
| 6 | `Project-Margay/Hardware/KiCAD/Margay.kicad_pcb`, `Production/Margay_BoM_3v0_-_2026-11-04.csv`, `README.md` | footprint, sides, order codes, sleep figure | used |
| 7 | `NW-Status/studies/okapi-hardware-audit/okapi-v0.8-particle-power-plan.md` | v0.8 planned changes | read in full |
| 8 | `gh issue view` 62, 63, 67, 76, 79 on NorthernWidget/Project-Okapi | v0.8 changes, FT231X supply, UART question | read in full |
| 9 | `~/.claude/projects/.../memory/user_sourcing_criteria.md` | sourcing rules | read |
| 10 | `https://www.st.com/resource/en/datasheet/<part>.pdf` by curl (8 parts) | datasheets | DEAD END: st.com does not answer curl (timeout, exit 124); a retry with browser-like headers was refused by the session's permission system and was not pursued |
| 11 | WebFetch of `https://www.st.com/resource/en/datasheet/stm32l452re.pdf` and of the st.com product page | datasheet | DEAD END: timeout 60 s, twice |
| 12 | curl probes of digikey.com, mouser.com, octopart.com, alldatasheet.com, trustedparts, oemsecrets, snapeda, newark, tme, arrow | reachability | all 403 or no answer from curl; not pursued by curl |
| 13 | `https://raw.githubusercontent.com/STMicroelectronics/STM32_open_pin_data/master/mcu/` | ST's own pin and alternate-function data (the CubeMX database, published by ST) | reachable (200); used for the pin budget |
| 14 | WebFetch `https://www.digikey.com/en/products/detail/stmicroelectronics/STM32L452RET6/6621836`, 2026-11-25 | price, stock, lead time | used: 497-17219-ND, 0 in stock, Active, 52 weeks lead time, $8.79 at 1, $5.72710 at 100; -40 to 85 C; 52 I/O |
| 15 | WebFetch Digi-Key detail pages STM32U575RIT6/18085748, STM32U385RGT6/26254380, STM32U535RET6/21349099, 2026-11-25 | price, stock, lead time | used (report 1a) |
| 16 | WebFetch Digi-Key keyword searches STM32L433RCT6, STM32U083RCT6, STM32L496RGT6, STM32U575CIU6, STM32L452CEU6, 2026-11-25 | detail links, price at 1 | used; stock mostly not shown on search pages |
| 17 | WebFetch Digi-Key STM32L433RCT6/6132753, STM32U575CIU6/18085684; searches STM32L476RGT6, ATMEGA1284P-MUR, STM32U535CEU6, STM32U385CGU6; 2026-11-25 | price, stock | used (report 1a) |
| 18 | WebSearch "STM32L452RE datasheet DS11912 ..." | datasheet mirror | found only search summaries; chipdip mirror (static.chipdip.ru/lib/697/DOC028697060.pdf) is a 10-page document, not the datasheet: DEAD END |
| 19 | WebSearch "stm32u575ri.pdf DS13737 mouser/farnell/digikey" | datasheet mirror | no distributor copy; confirmed DS13737 Rev 10, July 2024 exists on st.com |
| 20 | Internet Archive copies of st.com datasheets, `https://web.archive.org/web/<timestamp>id_/https://www.st.com/resource/en/datasheet/<file>.pdf`, text extracted with pdftotext into scratch `stm32-hw/dl/` | datasheet tables | used. Obtained: stm32l452re.pdf capture 20261116 = DS11912 Rev 7 (October 2020; a later revision may exist on st.com, not checked); stm32l433rc.pdf capture 20260311 = DS11449 Rev 8 (July 2024); STM32L496RG.pdf capture 20250428 = DS11585 Rev 19 (June 2024); stm32u575ri.pdf capture 20260612 = DS13737 Rev 10 (July 2024); stm32u385rg.pdf capture 20260209 = DS14830 Rev 2 (February 2025); stm32u545re.pdf capture 20261001 = DS14216 Rev 5 (May 2025); stm32u535ce.pdf capture 20241202 = DS14217 Rev 4 (December 2023); stm32l4p5zg.pdf capture 20250601 = DS12903 Rev 3 (March 2021) |
| 21 | Internet Archive copies of stm32u083rc.pdf, stm32u083mc.pdf, stm32u073rc.pdf, stm32l4p5re.pdf, stm32l4p5ve.pdf, stm32u535re.pdf | datasheets | DEAD END: each capture arrives truncated (exactly 5,242,880 or 1,048,576 bytes) and cannot be opened. The STM32U083/U073 datasheet was not read |
| 22 | ST STM32_open_pin_data (GitHub, commit 45c04599, 2026-11-16, "Subset of official release STM32CubeMX 6.19.0"), files `mcu/STM32L452R(C-E)Tx.xml`, `STM32L452C(C-E)Ux.xml`, `STM32L433R(B-C)Tx.xml`, `STM32L476R(C-E-G)Tx.xml`, `STM32L496R(E-G)Tx.xml`, `STM32L4P5R(G-E)Tx.xml`, `STM32U575RITx.xml`, `STM32U575RITxQ.xml`, `STM32U575CIUx.xml`, `STM32U535RETx.xml`, `STM32U535CEUx.xml`, `STM32U385RGTx.xml`, `STM32U385CGUx.xml`, `STM32U375RGTx.xml`, `STM32U083RCTx.xml`, `STM32U083CCUx.xml` | pins, alternate functions, peripheral instances, wake-up pins, flash, RAM | used |
| 23 | Internet Archive copy of ST AN2606 (capture 20261113) = AN2606 Rev 71, 584 pages | bootloader interfaces and entry patterns | used |
| 24 | Internet Archive copy of ST AN4879 (capture 20261005), 29 pages | USB hardware guidance | read in part (see below) |
| 25 | Microchip `ATmega164A_PA-324A_PA-644A_PA-1284_P_Data-Sheet-40002070B.pdf` (ww1.microchip.com, direct) | power-down current | used |
| 26 | WebFetch Digi-Key pages: STM32U535CEU6/21348967, STM32U385CGU6/26254366, STM32L476RGT6/5344353, STM32L496RGT6/6691395, and keyword searches FT231XQ-R, MCP23018T-E/MJ, ECS-80-12-30-JGN-TR, USBLC6-2SC6, 67997-206HLF, MCP4726A2T-E/CH, ADS1115IDGSR; 2026-11-25 | price and stock of parts added and removed | used (report 1d) |
| 27 | Internet Archive copy of ST AN4879 = Rev 12, June 2026 | USB ESD parts, clocking, VBUS sensing | used: Table 11 names USBLC6-2SC6 (+ ESDA7P60-1U1M on VBUS) for USB FS; section 2.4 crystal-less clocking from SOF; section 2.5 transceiver supply 3.0 to 3.6 V; section 2.6 VBUS sensing through a divider, PA9 below 4 V |
| 28 | WebFetch Digi-Key STM32U575RIT6 (second read for stock), keyword searches STM32U575VIT6 and STM32L452CEU6; 2026-11-25 | stock | stock not shown for any of the three; STM32U575VIT6 $13.01 at 1; STM32L452CEU6 Active, 52 weeks, $8.38 at 1, $5.44340 at 100 (an earlier fetch of the same search page gave $5.18154 at 260) |
| 29 | WebSearch "STM32 longevity commitment 10 years ..." | lifecycle | search summary only: 10-year program, renewed annually; per-part dates not obtained |
| 30 | WebSearch "STM32 lead times 52 weeks 2026 ..." | market | trade and broker articles, mutually inconsistent; indicative only |
| 31 | WebSearch "pin-compatible alternative STM32L4 STM32U5 GigaDevice ..." | second source | GD32L233/L235 are Cortex-M23; no drop-in found; one query only |
| 32 | WebFetch `https://www.ti.com/product/TPS797`, 2026-11-25 | core regulator rating | 50 mA, 1.2 uA quiescent, 1.8 to 5.5 V in, 105 mV dropout at 10 mA |
| 33 | Scratch scripts `stm32-hw/nets.py`, `pinsum.py`, `pintab.py`, `assign.py` | netlist parsing, pin-data checks | the pin assignment in report section 2.1 and the pad-map comparison in 1c are their output |
| 34 | LQFP64 / UFQFPN48 mechanical tables in DS14217 | package dimensions | DEAD END: my grep for the table failed and was not retried |
