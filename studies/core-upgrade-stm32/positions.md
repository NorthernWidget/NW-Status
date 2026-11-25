# Core upgrade to an STM32: positions taken so far

Andy's stated positions and decisions on the possible STM32 core, recorded as they are made. The design points are written from the agent reports in `sources/` and from this file. Nothing here is a decision to change the core.

## Decision: stay on the ATmega1284P (Andy, 2026-11-25)

Made after the lead-time figures (STM32L452RET6: 0 in stock and 52 weeks at Digi-Key and Mouser; about 30 weeks for the U5 and U3 parts checked).

In Andy's words:
- "This fact is what would continue my reliance on the 1284p. By itself, nothing else."
- "We stay with the 1284p until there's a reliable chip that can do better with limited need to change anything."
- "When we upgrade, we should upgrade our entire stack so that every data logger retains its interoperability and we can roll out a single unified major big number rollover upgrade release."
- "This means that we can then even keep working on updates for that lower number for our Atmega 1284p devices while simultaneously updating our support for the new devices."
- "This is the decision."

What follows from it:
1. Okapi v0.8.0 and Margay are designed on the ATmega1284P. The serial-port question is answered on that chip (Project-Okapi #79 and #80).
2. A future core is chosen for every logger at once. An Okapi-first move, as the design points first recommended, is not the plan.
3. The change of core is a major-version boundary across the logger stack. The earlier major version continues as the ATmega1284P line.
4. The trial compile and the Nucleo bench test wait until the question is opened again.

## Licensing of the USB code (Andy, 2026-11-25)

The firmware study found that the STM32duino core's USB device code is under ST's SLA0044 license, which its own notice says is not an open-source license and must not be placed under open-source terms. The Northern Widget libraries are GPL-3.0.

Andy's position: this "seems like a reasonable, straightforward exception, and/or like something that can be very reasonably managed by isolating which part of the system is under GPL and which part is not."

To carry into the design points as an open item, with the routes:
1. A written linking exception added to the GPL-3.0 libraries by their copyright holders (Andy and Bobby Schulz, and anyone else who holds copyright in them), naming the ST USB code.
2. Separation by license terms. A firmware image links every part into one program, and keeping the files apart does not by itself separate them under the GPL. The separation has to be written into the license: the exception of item 1, or the LGPL for the libraries, as the Arduino core uses.
3. A USB stack under a permissive license (TinyUSB is MIT; its support under STM32duino is unchecked).
4. A build without USB serial in the firmware.

Status: not legal advice, and unconfirmed by anyone qualified. An exception would touch the library standard (the `LICENSE` file and the license fields in `CITATION.cff` and `.zenodo.json`) in every library that an STM32 logger compiles.

## Context: Arduino boards on STM32 (from memory, 2026-11-25)

Arduino's Portenta H7, Giga R1 WiFi, Nicla Vision, and Opta use the STM32H747, on Arduino's own cores and not on STM32duino. ST maintains STM32duino. This shows that the platform is established. It does not test the combination of GPL-3.0 firmware with ST's USB code.
