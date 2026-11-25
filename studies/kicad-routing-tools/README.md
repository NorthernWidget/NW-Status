# KiCad routing tools for Claude: four evaluated, and Freerouting installed

Use this to decide whether to install a third-party KiCad integration for routing. The answer on 2026-11-25 is no: drive Freerouting directly, with what the four taught.

Four agents each read one project's source and documentation and installed or ran nothing. Their reports are in `sources/`, each with its citations and its own list of what it could not verify. The ratings below are the agents' judgments, relayed and not re-checked.

## The four

| Tool | Version read | Code | Layout guidance | Safety | Maintenance |
|---|---|---|---|---|---|
| mcp-server-kicad (ProductOfAmerica) | 0.21.1 | High | Low | Medium | Low |
| kicad-mcp-pro (oaslananka) | 4.22.6 | Medium | Low | Medium | Medium |
| KiCAD-MCP-Server (mixelpixx) | commit 2e0ae6c | Medium | Low | Medium | High |
| mckicad | 2026.7.13 | Low | Low | Medium | Low |

What decides it for the job at hand (route the last connections on a board whose existing tracks must not move):

| Tool | Autorouter | Keeps existing tracks fixed | Routes chosen nets only | Runs DRC afterwards | Writes the board |
|---|---|---|---|---|---|
| mcp-server-kicad | Freerouting 2.5.0, downloaded and hash-checked | No | No | Yes, counts only | To a copy |
| kicad-mcp-pro | Freerouting, user-supplied | No | By excluding the others | No | In place, no backup |
| KiCAD-MCP-Server | Freerouting, user-supplied | Only for nets left out of the job | Yes | No | In place |
| mckicad | Freerouting as a fallback | No (the option exists and is never used) | No | No | In place, with a backup |

Further facts that weigh against installing:
1. None reaches KiCad's interactive push-and-shove router. Every one that autoroutes does it through Freerouting.
2. None ships routing guidance worth learning as a method. The skill texts are generic checklists or tool indexes.
3. mcp-server-kicad's plugin installs a hook that blocks reading and editing `.kicad_sch` and `.kicad_pcb` files directly, which is how this workspace works. Its author put it in maintenance mode in October 2026 after measuring plain Claude Code as more accurate than the plugin (the author's own figures: 18 of 18 against 3 of 18).
4. kicad-mcp-pro exports only through a `kicad-cli` Specctra command that KiCad 10.0.8 does not have, and requires Python 3.13.
5. mckicad's released version, by reading, writes nothing to a KiCad 10 board and reports success.

## What they taught, for driving Freerouting ourselves

1. Lock every existing track and via before the Specctra export. KiCad writes a locked track as fixed, and its session import deletes every unlocked track and keeps the locked ones (KiCad source, `specctra_export.cpp` and `specctra_import.cpp`, read by two agents). Done on the Okapi prototype: 4,050 fixed items in the export.
2. Run Freerouting with its analytics, API server and GUI off, and on one thread: its multi-threaded optimizer is reported to create clearance violations.
3. The Specctra export carries neither the `.kicad_dru` rules nor footprint-level keepouts. Judge the result with `kicad-cli` DRC against the project's own rules.
4. Work on a copy in a fresh directory, compare DRC violations by identity and not by count, and check that the set of existing tracks is unchanged afterwards.
5. A session import can displace footprint texts and reset a via drill. Compare the board before and after for more than tracks.

## Freerouting on this machine

Installed 2026-11-25 in `~/.local/share/freerouting/`, from the project's GitHub release v2.5.0:

| File | Size | SHA-256 check |
|---|---|---|
| `freerouting-2.5.0.jar` | 64,599,107 bytes | matches GitHub's digest for the release asset |
| `cli/freerouting-cli` (from `freerouting-cli-2.5.0-linux-x64.tar.gz`) | 20,714,066 bytes packed | matches the release's checksum file |

State:
1. The jar needs Java 25 (class file version 69). This machine has Java 21. `openjdk-25-jre-headless` is available from apt.
2. The self-contained command-line build runs without Java, and it failed on the Okapi board: an internal error in its routing loop (`UnsupportedFeatureError ... ComponentOutline`), after which it hung until a 9-minute timeout and wrote no session file.
3. Its settings file, `~/.config/freerouting/freerouting.json`, was written with telemetry and analytics on. Both are now off there, with the GUI. Two `--help` runs happened before that change.

4. A Temurin Java 25 runtime is unpacked beside it (`jre25/jdk-25.0.5.1+2-jre`, checksum verified), and the jar runs with it. The system Java stays 21.
5. First run on the locked export of Project-Okapi's `prototype/sc16is752-qfn` board, 2026-11-25: Freerouting counted 786 items as unrouted, since it does not treat pins joined by copper pours as connected, ran a fan-out stage over 995 SMD pins, and was stopped by a 9-minute timeout in its third routing pass with no session file. It must be limited to the bridge's nets before it is useful here.

6. Three ways of limiting it were then tried with `studies/okapi-hardware-audit/tools/okapi-bridge-proto/freeroute_bridge.py`, and none gave a usable result on Okapi:

| Attempt | What Freerouting did |
|---|---|
| Every other net in a second net class, passed to `-inc` | Fanned out 914 SMD pins anyway and ended with 792 unrouted; it added copper to 31 nets that it was told to ignore |
| Other nets' pads made netless, their tracks dropped from the export | Routed all seven chosen nets in 23 s, across copper that it could not see |
| Other nets' pads made netless, their tracks kept as fixed | Reported 8,984 clearance violations in the board as loaded, and routed two of seven nets |

The third is the correct setup, and its result says why Freerouting does not fit this board: Okapi's tracks sit at the fabricator's minimum clearance, and Freerouting's own clearance model calls that existing copper a violation. No existing track or via moved in any attempt.

**Superseded the same day: the third row was my export's fault, not Freerouting's.** The obstacle board was a bare copy with no project file beside it, and KiCad then exports its default 0.2 mm clearance; the board's net class says 0.127 mm (`Okapi.kicad_pro`). With the project file copied beside the obstacle board (`freeroute_bridge.py` now requires it and prints the clearances it exported), the same run on the same placement (Project-Okapi c42a60c) routed SCL, SDA_OB, RST and both crystal nets in 7 minutes. SDA_OB is a net for which the grid router found no route. KiCad's DRC on the result, under the board's own rules: 6 clearance errors, each against one of the four 6 mil via rules in `Okapi.kicad_dru`, which the Specctra export does not carry; 4 track-width errors on short bottom segments of one crystal net; SCL and SDA_OB one connection short each; the PRIME pair not routed. No existing track or via moved. Freerouting still reports 6,282 violations in the board as loaded; they are among the fixed items and did not stop it.

Next for Freerouting: give the DSN the 6 mil clearances by type (track to via, via to via, pad to via), and run it on a site where room has been made first.

Before that correction, what routed the bridge was the session's own grid router on a 0.025 mm grid with the board's exact clearances (`router.py` with `order_search.py`, same directory). It has no rip-up, so the order of the connections decides the result; 22 random orders left between one and five jobs unrouted. Project-Okapi 1466d49 holds the best: 7 connections open of 25.
