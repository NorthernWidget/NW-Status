# Okapi: what the telemetry-socket and serial-bridge changes cost in routing

Board: Project-Okapi `Hardware/KiCAD-10import/Okapi.kicad_pcb` at 8e5b954 (2026-11-25), two copper layers, parts on the top side only. Placement and distances only: nothing here is routed, and Andy does the layout. The parts come from Project-Okapi #62, #79, #80, #81 and #82.

The method is the v0.7.0 room study's (`okapi-v0.7-room-study.md`), with its occupancy grid and search unchanged. "As routed" means that the new part's pads clear every existing track, via and pad by 0.15 mm. "Tracks move" means that only a courtyard-clear place exists. Every distance is a straight line to the nearest copper of the net, and a routed track is longer.

## The UART nets branch at the processor

| Net | Branch point, from the IC1 pad | First arm | Second arm |
|---|---|---|---|
| `TX` (pad 10) | 3.2 mm | 30.4 mm to MS1, then 15.1 mm to J9 | 62.0 mm to R40 (FT231X) |
| `RX` (pad 9) | 4.3 mm | 35.2 mm to MS1, then 17.8 mm to J9 | 61.9 mm to R38 (FT231X) |
| `TX_EXT` (pad 12) | 1.6 mm | 29.5 mm to U29 (PRIME) | 46.4 mm to U42 (SEC) |
| `RX_EXT` (pad 11) | 1.9 mm | 28.7 mm to U29 (PRIME) | 47.6 mm to U42 (SEC) |

Pads 9 to 12 sit together at IC1's lower-left corner: pad 10 is 1.56 mm from pad 12, and pad 9 is 1.00 mm from pad 11. Each net is a star within 5 mm of the processor. Giving UART1 to the sockets (#79, option 1) therefore changes copper at that corner and leaves the long arms where they are:
1. The socket arms of `TX` and `RX` leave pads 10 and 9 and land on pads 12 and 11.
2. The PRIME and SEC arms of `TX_EXT` and `RX_EXT` leave pads 12 and 11 and land on the bridge chip, one pair per channel.
3. The FT231X arms do not change.

IC1's fanout at this corner is already to be rerouted for its decoupling capacitors (#17).

## Room for the new parts

| Part | Package | Place | Fits as routed | From its target |
|---|---|---|---|---|
| Bridge, SC16IS752IBS | HVQFN-32, 5 x 5 mm | (135.50, 106.20) | yes | 10.83 mm from IC1 pads 11 and 12 |
| Bridge, SC16IS752IPW | TSSOP-28 | (139.80, 112.90) | no, tracks move | 8.12 mm from IC1 pads 11 and 12 |
| Bridge crystal | 3.2 x 2.5 mm (estimate) | (127.60, 104.30) | yes | 8.13 mm from the HVQFN bridge |
| Second expander, MCP23018 | QFN-24 | (139.60, 70.50) | yes | 13.53 mm from U8 |
| Second expander, MCP23018 | QFN-24 | (142.52, 114.60) | no, tracks move | 5.5 mm from U41 |
| Module translator, TXS0104 | VQFN-14 | (160.00, 99.10) | no, tracks move | 2.10 mm from the socket lines |
| Module translator, TXS0102 | X2SON-8 | (155.80, 99.10) | yes | 4.20 mm from the TXS0104 |
| OR part on `WD_DONE` | 0402 | none within 10 mm of U8 pin 4 | no | |

Nearest copper of the nets each part needs:

| Part and place | `SDA_OB` | `SCL` | Supply | Signal nets |
|---|---|---|---|---|
| Bridge, HVQFN at (135.50, 106.20) | 11.11 mm | 8.01 mm | `3V3_AUX` 5.43 mm | `TX_EXT` 4.02 mm, `RX_EXT` 3.50 mm |
| Bridge, TSSOP at (139.80, 112.90) | 4.50 mm | 0.48 mm | `3V3_AUX` 6.28 mm | `TX_EXT` 3.23 mm, `RX_EXT` 3.61 mm |
| Expander at (139.60, 70.50) | 38.87 mm | 39.21 mm | `3V3_CORE` 12.13 mm | `WD_DONE` 11.28 mm, `PARTICLE_3V3` 2.75 mm |
| Expander at (142.52, 114.60) | 1.8 mm | 1.2 mm | `3V3_CORE` 3.3 mm | `WD_DONE` 21.6 mm, `PARTICLE_3V3` 20.5 mm |

## Reading

1. The serial change is local. It needs no long track redone, and it lands in a corner that #17 already reroutes.
2. The bridge fits as routed only in the HVQFN-32 package. The TSSOP-28 needs tracks moved under it.
3. The second expander has two homes. Beside U10 it moves no track and needs two I2C tracks of about 39 mm. Beside U41 its I2C is 1 to 2 mm away, tracks move under it, and three or four slow lines run 20 to 32 mm to the telemetry block.
4. The place beside U10 is at the edge of the notch that #69 fills. That adds a free 25 x 35 mm block for the expander and for anything else the telemetry block gains.
5. Nothing fits beside U8. An added source for `WD_DONE` joins the net elsewhere along its 39.3 mm.
6. The board has two layers, and #24 already records broken ground under the regulators. Each new crossing on the bottom layer cuts the ground further.

Reproduce: in `tools/okapi-room-telemetry/`, run `python3 room_telemetry.py qfn` and `python3 room_telemetry.py tssop`. The outputs are `runs_qfn.txt` and `runs_tssop.txt`. The branch table comes from a shortest-path search along each net's track segments.
