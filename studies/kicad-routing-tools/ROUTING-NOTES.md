# Routing a part into a finished board: what works, what does not, and how to delegate it

A working log, begun 2026-11-25 on the Okapi SC16IS752 bridge (Project-Okapi #80). Add to it as the work goes; every line here was paid for. The tools named are in `studies/okapi-hardware-audit/tools/okapi-bridge-proto/` unless a path says otherwise.

Status of this file: the method is being built. Sections 1 and 2 are findings. Section 3 is the mechanism as it stands, with what is not yet proven marked.

## 1. Advice to the future, in the order to apply it

1. **Survey the whole board before touching one site.** The first attempts went into two sites chosen by eye, a TSSOP beside U41 and the QFN in the western pocket. A survey of every place the part fits (`site_survey.py`), with distances to each net it needs, took minutes and showed that the first site could never reach the I2C bus.
2. **Test against the board's real outline, never its bounding box.** `GetBoardPolygonOutlines(poly, True)` then `poly.Contains(point)`. Okapi is L-shaped, and a survey on the bounding box offered a large "open area" that is not board.
3. **Make the room first, then route** (Andy, 2026-11-25). Size the room as the part's land, plus an escape channel on each side for the pins that leave there, plus via sites, plus the support parts (crystal, load capacitors, decoupling) at their proper distances. Clear it, route what the clearing disturbed, pass DRC, commit. Only then place and route the new part. Clearing exactly the land plus 0.35 mm and routing everything at once stalled at 6 to 16 failed connections of about 30 at every site tried.
4. **Cost a site by what making its room takes, not by the copper under the part.** Andy's weights: switches move first ("pretty insensitive to anything"); a part placed for convenience is not a constraint; a power track is displaced whole and never kinked ("displacement is better than kinks"); integrated circuits and connectors cost the most.
5. **Ask which existing part could trade places.** `s1_home.py` found exactly one home for switch S1, and it was the clear pocket where the bridge had first been put. A swap is often the cheapest move.
6. **Read the net topology before planning cuts.** With the UART trunk cut off IC1's pads, each trunk net is still one piece that reaches both level shifters. That one fact frees the site from the trunk's geometry: a channel can tap the trunk anywhere.
7. **Check pin handedness against the copper it must meet before running anything.** Three rounds of trials had the two channels assigned to the wrong halves of the trunk. Draw the rotated pin order (KiCad's positive rotation is counterclockwise on screen: the west side goes to the south), then assign.
8. **Give an autorouter the board's own rules, and print what was exported.** A board copied without its `.kicad_pro` exports KiCad's default 0.2 mm clearance. Freerouting then reported 8,984 violations on Okapi and routed almost nothing, and that was recorded as "Freerouting does not fit this board" for half a day. With 0.127 mm it routed five of seven nets.
9. **KiCad's DRC under the project's own rules is the only judge.** A router's own count of routed nets or violations is a progress report.
10. **Compare the set of existing tracks before and after every automated step.** Every tool here does, and the count of lost or changed items has been zero each time it mattered.
11. **When a sweep plateaus, stop sweeping.** Eighteen runs at 6 or 7 failures of 32 said the configuration was wrong, and more orders would not have changed it. Look at one failure closely instead.
12. **State a cause as untested until a run tests it.** "The trunk gap is too short for four vias" was tested by a longer gap and was not the cure.

13. **Keep the good** (Andy, 2026-11-26). When a net must change, remove only the part that must change. The link between Okapi's two gate inputs is drawn at 0.152 mm with two vias and a bottom hop past a 0.4 mm ball; deleting the whole net and asking a router for it back at 0.2 mm failed in every order. Keeping the link and re-laying only the lead from the switch worked at once.
14. **Check which neighbors a part's position was serving before moving its friends.** The gates looked like they belonged with switch S1. Their outputs go to the two power switches beside them, so moving them would have traded one long line for three.
15. **A part's holes are part of its footprint.** Scan a new position for its unplated holes against copper on both layers, not only its pads against the top.
16. **A new track can cut a pad off from its pour.** DRC reports it as two pieces of one zone. Look for a pad inside the small piece; if there is one, give it its own track or via. If there is none, the piece is only a sliver.
17. **Run the gate on the moves alone.** Each of the last four faults (a hole clearance, a supply via not replaced, a pruned live segment, an isolated pad) showed in the room-making stage with nothing new on the board, and each had one cause.

## 2. What works and what does not

### Works

| Thing | Evidence |
|---|---|
| Freerouting 2.5.0 on chosen nets only, around fixed copper | `freeroute_bridge.py`: make an obstacle board (other nets' pads made netless, pours removed, every track locked), export, route, import into the obstacle board, copy only the new items onto the real board. 7 minutes for seven nets; no existing item moved |
| The session's grid router on a 0.025 mm grid, margin 0.006 | Routed 18 of 25 bridge connections at the first site (Project-Okapi 1466d49), DRC 0 errors |
| An order search around a router with no rip-up | `order_search.py`: 22 random orders gave between 1 and 5 failed jobs; the order decides the result |
| Planned segments for a short, critical pair | Channel B at the first site, by coordinates, DRC clean at once |
| Rip a zone and re-lay it | `site_trials.py` cuts top tracks at a rectangle's edge, drops what is stranded, and re-joins each net |
| Displacing a power track along its own diagonal | `shift_3v3_aux`: 1.01 mm east, two corners where there were seven, 0.195 mm from its neighbor |
| Room first, with a fence | `make_room.py`: a block of top-layer tracks on a net of its own fills the room while the router re-lays what the moves disturbed, then is removed. Project-Okapi 6715b14: S1 moved, 3V3_AUX displaced, DRC 0 violations and 0 unconnected with the room empty; 4,214 of 4,241 existing items unchanged |
| Freerouting with clearances by type and a narrower track | `freeroute_bridge.py` writes `wire_via`, `via_via`, `pin_via` and `wire_pin` at 152.4 into the DSN and takes `FR_WIDTH`; Freerouting 2.5.0 accepted both |
| Trimming a dead end back to its last join | `trim` in `make_room.py` |
| pcbnew from Python for placement, cuts and checks | With the traps in section 4 respected |

### Does not work

| Thing | What happened |
|---|---|
| Freerouting given the whole board | Counts every pin joined by a pour as unrouted (786 items) and fans out 995 pins |
| Freerouting's `-inc <net class>` to ignore nets | Not honored in the fan-out stage; it added copper to 31 ignored nets |
| Dropping other nets' tracks from the export | It routes straight across copper it cannot see |
| Freerouting's self-contained `freerouting-cli` | Internal error on this board, then a hang |
| The grid router at 0.05 mm | Cannot land a track in this board's 0.16 mm gaps; joined 2 to 8 of 14 nets |
| Any site near Okapi's I2C bus by re-laying tracks alone | Three sites trialed, 8 to 16 failures of about 30 each |
| Four third-party KiCad integrations for Claude | None keeps existing tracks fixed while routing the rest (`README.md` here) |
| A site's "copper beneath" as its score | Ranks a site that has no escape room above one that has |
| Freerouting on the fine link at Okapi's gates | Given the whole of Net-(S1-P) to lay at 0.1524 mm on master, it laid one of two connections (2.93 mm, 12 s) and left the one to U11's ball open in all ten passes. One run at default costs; other settings not tried, result not yet put through DRC |
| `prune` in `router.py` after a re-lay | It removes a whole segment whose end is free, including the part a new track joined in its middle; FAULT_SEC lost U41 that way |
| Stitching a pour by comparing outlines across zones | A script written for it treated other zones' outlines as islands and added three vias that were not needed; removed, script not kept |
| Fencing the room down to the next parts | U11 and U14 can only be reached from the north; with the fence against them S1's line had no way in. 1.2 mm was left |

### Known gaps in the Freerouting hand-off

1. The Specctra export carries one clearance per net class. Okapi's 6 mil rules around vias and through-hole pads (`Okapi.kicad_dru`) are lost, and all six clearance errors in the first good run were against them. To do: write them into the DSN by clearance type.
2. Freerouting does not treat a pour as copper of its net. Ground and supply pins that a pour would join must be left out of its job, or it routes tracks for them.
3. It left four short segments under the board's minimum track width on one net. Cause not yet found.
4. Its report of violations "in the loaded design" (6,282 with the right clearance) is about the fixed obstacles and did not stop it. Not yet understood in full.

## 3. The mechanism: coordinator and routers

The coordinator (Claude) decides and checks. The routers do the search. A step is handed off only with its inputs fixed and its acceptance test stated.

| Stage | Who | Input | Output | Gate before the next stage |
|---|---|---|---|---|
| 1. Survey | script | master board, the part's land, the nets it needs | every site, with what is in the way | reviewed by the coordinator; real outline used |
| 2. Size the room | coordinator | pin map at each rotation, support parts | a rectangle list and a move list with costs | channel width per side stated in tracks |
| 3. Make the room | coordinator plans, router re-lays | move list | board with the room empty | DRC 0 errors, 0 unconnected, parity as before; existing-track comparison; commit |
| 4. Place | script | room, hand-chosen places | board with parts placed, nets assigned | courtyards clear; decoupling within 3 mm of its pin |
| 5. Route signals | Freerouting | obstacle board, chosen nets, the board's rules | new tracks only | DRC; existing-track comparison |
| 6. Route what is left | grid router, or planned segments | the open connections by name | new tracks | DRC |
| 7. Supply and ground | grid router `attach`, then the pours | pads by name | tracks and vias to the pour | DRC with pours refilled; 0 unconnected |
| 8. Record | coordinator | everything above | commit on a prototype branch, figure, numbers | round trip identical |

Rules of delegation:

1. One stage, one commit, one set of numbers. A stage that fails its gate is not built upon.
2. The coordinator never accepts a router's own claim of success. It runs the gate.
3. Work goes to a copy in a fresh directory. The project's board changes only by copying in a result that passed.
4. A long run goes to the background with its log in a file, and the coordinator reads the log before deciding anything.
5. What a run was given (board commit, nets, rules, seed, window) is printed at the top of its log, so a result can be reproduced.

Stage 3 passed its gate on 2026-11-26 (Project-Okapi 6715b14, branch `prototype/sc16is752-s1-swap`). The DSN clearance types are built. Not yet built: the room-sizing step as code; one driver that runs stages 3 to 8 from a job file. Not yet proven: that stages 4 to 8 complete the bridge in the room.

## 4. Traps in the tools

1. pcbnew: remove items with `RemoveNative`; `Remove` corrupts the bindings for the rest of the script.
2. pcbnew: `Save` rewrites the `.kicad_pro` beside the board. Restore it from git afterwards.
3. pcbnew: `LoadBoard` reads the project file of the same basename. No project file, default rules.
4. pcbnew: `FindFootprintByReference` returned unusable objects after removals; build a dict from `GetFootprints()`.
5. KiCad's Specctra import deletes unlocked tracks and keeps locked ones. Never import a session into the real board.
6. KiCad's Specctra export drops a track that has no net. Obstacles keep their nets; their pads lose them.
7. A shell loop that waits with `pgrep -f <pattern>` matches itself and never ends, and `pkill -f` on a pattern in its own command line kills its own shell. Collect process IDs and `wait` on them.
8. Four router processes at once on this machine slow each other and a Freerouting run alongside them; a round that took 15 minutes alone took over 40.
9. Freerouting needs Java 25 (`~/.local/share/freerouting/jre25/`), one thread (`-mt 1`), and its analytics off.
