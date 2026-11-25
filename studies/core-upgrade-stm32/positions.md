# Core upgrade to an STM32: positions taken so far

Andy's stated positions and decisions on the possible STM32 core, recorded as they are made. The design points are written from the agent reports in `sources/` and from this file. Nothing here is a decision to change the core.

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
