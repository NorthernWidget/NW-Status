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
2. The bridge fits as routed only in the HVQFN-32 package. The TSSOP-28 needs tracks moved under it. (Superseded in part, 2026-11-25: "tracks moved" understates it. See the routing prototype below.)
3. The second expander has two homes. Beside U10 it moves no track and needs two I2C tracks of about 39 mm. Beside U41 its I2C is 1 to 2 mm away, tracks move under it, and three or four slow lines run 20 to 32 mm to the telemetry block.
4. The place beside U10 is at the edge of the notch that #69 fills. That adds a free 25 x 35 mm block for the expander and for anything else the telemetry block gains.
5. Nothing fits beside U8. An added source for `WD_DONE` joins the net elsewhere along its 39.3 mm.
6. The board has two layers, and #24 already records broken ground under the regulators. Each new crossing on the bottom layer cuts the ground further.

Reproduce: in `tools/okapi-room-telemetry/`, run `python3 room_telemetry.py qfn` and `python3 room_telemetry.py tssop`. The outputs are `runs_qfn.txt` and `runs_tssop.txt`. The branch table comes from a shortest-path search along each net's track segments.

## Routing prototype for the TSSOP-28, 2026-11-25

Andy asked for a prototype of the reroute with the TSSOP-28. It is on Project-Okapi's branch `prototype/sc16is752-bridge` (local), with the part in NW-Cold-Silicon (`TSSOP28`, `SC16IS752IPW`). The tools are in `tools/okapi-bridge-proto/`.

What is done:
1. Schematic (2c7f011): U46 with a crystal, two load capacitors and a decoupling capacitor, and one UART pair for each sensor bus. Netlist as intended, ERC endpoints 0 and 0, seventeen sheets identical on the round trip.
2. Board (0696b99): U46 at (139.30, 112.70), rotated 90, with its support parts placed. Each track that met a new pad is cut at the pad and the rest left in place. DRC with the pours refilled: 0 errors, 13 dangling-track warnings (the cut ends), 27 unconnected, parity 0.

What is not done: the routing. A two-layer maze router written for this (`router.py`) joined 5 to 8 of the 14 nets in each of four attempts and never all of them. `route_report.json` holds the last attempt.

Why, from the board:
1. The place is on the UART and GPIO trunk. `TX_EXT`, `RX_EXT`, `GPIO_0` and `GPIO_1` leave IC1 westward along y = 110 and turn south at x = 136.2 to 137.3. A TSSOP-28's two pad rows are fences 9 mm long, and at this place both rows cross the trunk.
2. The bottom layer under the part is full where the trunk runs: ten vertical tracks between x = 133.5 and 140.4, 0.4 to 0.5 mm apart. It is free between x = 140.7 and 144.0, which is where a crossing has to go.
3. The bundles are spaced at 0.36 to 0.38 mm between centers, 0.16 mm gaps against a 0.127 mm rule. A track cut out of its slot fits back only in that slot.
4. Turned the other way (rows north-south, with the trunk passing under the body) the part does not fit: XTAL1 above and S2 and U41 below leave 8.6 mm for a 10.2 mm courtyard.
5. At 90 degrees the pins do fall well: 3 and 4 (TXA, RXA) over the PRIME arm, 23 and 24 (TXB, RXB) facing the trunk, 5 (RESET) beside `RST`, and 13 and 14 (SCL, SDA) beside the I2C tracks. The PRIME arm's two tracks arrive in the opposite order to pins 3 and 4, which costs a crossing.

Reading: the earlier figure for the TSSOP-28, six nets and 33 to 38 mm of track, counted what lies under the part and not what it takes to get those nets around it. Routing it here is a re-plan of this corridor by hand, with vias in the free bottom-layer strip, and not a small local job. The HVQFN-32's place at (135.50, 106.20) is clear of all copper and beside the trunk, which makes it the easier package to route as well as to place.

![The board after the cuts, before any routing](figures/okapi-bridge-proto-cut.png)

In the figure a highlighted net is drawn in its color on both layers. Green and orange pads are U46's pins 3 and 4.

## The HVQFN-32 placed, 2026-11-25

Andy chose to try the HVQFN-32 after the Digi-Key check of the same day: SC16IS752IBS,128 19,571 in stock at $8.04, SC16IS752IPW,128 10,952 at $7.92 (read from the live pages by a fetch tool, not verbatim). The earlier $4.30 for the TSSOP-28 came from a stale search summary and is superseded: the two packages cost the same.

It is on Project-Okapi's branch `prototype/sc16is752-qfn` (local), beside the TSSOP-28 branch. The symbol `SC16IS752IBS` is in NW-Cold-Silicon, on the library's existing `MLF32-5X5` footprint, which is within the data sheet's SOT617-1 outline.

1. Schematic (9be93da): as the TSSOP-28's, with three VDD pins, three VSS pins and the center pad. Netlist as intended, ERC endpoints 0 and 0, seventeen sheets identical on the round trip.
2. Board (de0191c): U46 at (135.50, 106.20), turned 270 degrees, with C64, XTAL2, C62 and C63, every one clear of all existing copper. No track meets a new pad. The UART trunk is opened at its bend (2.84 mm of `RX_EXT` and 2.98 mm of `TX_EXT` removed), the half to U29 renamed `TX_PRIME` and `RX_PRIME` and the half to U42 `TX_SEC` and `RX_SEC`. DRC with the pours refilled: 0 errors, 4 dangling-track warnings (the cut ends), 27 unconnected, parity 0.

Why 270 degrees: pins 22 and 23 (TXB, RXB) are then on the south side, 0.3 mm above the trunk's horizontal run, with TXB west of RXB. On that run `RX_SEC` is the northern track and `TX_SEC` the southern, and both now end at x = 139.6, which lets RXB drop onto its track and TXB pass west of that track's end to its own, with no crossing. Pins 32 and 1 (TXA, RXA) are at the north-east corner, about 13 mm from the PRIME half by the east side.

What is open for the layout:
1. The PRIME pair needs one crossing in every rotation: the two pins sit at a corner in the opposite order to the two tracks. Swapping the channels (A to SEC, B to PRIME) moves the crossing to the other pair.
2. XTAL2 is 8.7 mm from its pins, which is far for a crystal. The clock is open in #80.
3. One decoupling capacitor is placed, 1.30 mm from VDD pin 13. The part has three VDD pins.

Not routed: eight trials (four rotations, two channel mappings, `qfn_trials.py`) joined 2 to 4 of 7 nets each. `router.py` does not route this board reliably, and the trials say nothing about whether a hand layout succeeds.

![The HVQFN-32 placed, with the trunk opened](figures/okapi-bridge-proto-qfn.png)

In the figure a highlighted net is drawn in its color on both layers: the brown track through U46 is `GPIO_1` on the bottom layer.

### Second placement, the same day

The 270-degree place left 0.85 mm beside the 8 MHz crystal's pad for the PRIME pair, and its crystal placeholder 8.7 mm from the clock pins. Project-Okapi 1755609 and then the next commit on the branch move U46 to (133.70, 107.30), also clear of all copper, at 0 degrees:
1. Channel B's pins face east, RXB north of TXB, as `RX_SEC` is north of `TX_SEC`. The pair is laid by planned coordinates, 5 to 6 mm on the top layer, with no via and no crossing, at least 1.3 mm from the crystal's pad.
2. The clock pins face the open area to the west, and XTAL2's place is 4.4 mm from them.
3. DRC with the pours refilled: 0 errors, 2 dangling-track warnings (the PRIME half's open ends), 25 unconnected, parity 0.

This is the evidence that the earlier routing failures were the router's: the pair it could not join in eight trials is laid in a dozen segments once each is planned. What the board itself imposes is one crossing for the PRIME pair, since the chip's two channels have the same pin order and the trunk's two halves are mirror images.

The figure above is redrawn for this placement.
