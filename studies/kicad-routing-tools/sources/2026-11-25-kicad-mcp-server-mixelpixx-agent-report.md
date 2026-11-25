STATUS: COMPLETE

# KiCAD-MCP-Server (mixelpixx): read-only evaluation, 2026-11-25

Repository state read: commit `2e0ae6cf8c37ff339e66c88e5f0a700098cde206` (2026-11-24T23:44:30Z), read through `gh api` only. Nothing was installed, cloned or executed. Line numbers below refer to files at that commit.

## Working notes (appended as found; consolidated sections follow at the end)

- Metadata (`gh api repos/mixelpixx/KiCAD-MCP-Server`): created 2025-04-26, pushed 2026-11-24, 3540 stars, 479 forks, license MIT, not archived.
- Languages (`.../languages`, bytes): Python 5161028; TypeScript 746324; PowerShell 45666; Shell 35447; JavaScript 28577.
- Tree: 537 files; 241 under `tests/`, 23 under `tests-ts/`, 72 under `python/commands/`, 34 under `src/tools/`, 6 under `src/prompts/`.
- Releases (`.../releases`): 12, first v2.3.0 on 2026-07-03, latest v2.9.0 on 2026-11-12.
- Node dependencies (`package.json` lines 42-47): `@modelcontextprotocol/sdk`, `dotenv`, `express`, `zod`.
- Python dependencies (`requirements.txt`): `kicad-python>=0.5.0`, `sexpdata`, `kicad-skip`, `Pillow`, `pymupdf`, `cairosvg`, `colorlog`, `pydantic`, `requests`, `python-dotenv`.
- Autorouting is a Freerouting wrapper over KiCad's SWIG `pcbnew.ExportSpecctraDSN` / `pcbnew.ImportSpecctraSES` (`python/commands/freerouting.py` lines 1584, 1895), not the IPC API.
- `autoroute` saves the board in place after import (`freerouting.py` line 1926, `_save_board` line 1292 `self.board.Save(board_path)`). No backup copy is made in that function.
- `autoroute` does not run DRC itself; the guide tells the user to run `run_drc` afterwards (`docs/FREEROUTING_GUIDE.md` lines 127, 202).
- Existing tracks: the code states "ImportSpecctraSES removes the board's unlocked tracks and adds the session's wires, but keeps locked ones (checked on KiCad 10.0.8 ...)" (`freerouting.py` lines 421-423). The tool locks only tracks of nets left out through `routeNets`/`excludeNets` (line 1892); tracks on nets inside the job are replaced by what the session file holds.
- `routeNets`/`excludeNets` remove nets from the DSN `(network)` and turn their existing wires and vias into keepouts (`freerouting.py` lines 209-331).
- Manual routing tools are primitives. `route_trace` builds one `pcbnew.PCB_TRACK` between two given points and adds it (`python/commands/routing.py` lines 895-915). `route_pad_to_pad` draws one straight segment between two pad centers, or two segments and a via when the footprints are on opposite sides (lines 755-831). Neither checks for obstacles or clearance.
- `route_trace` silently leaves the track without a net when the named net does not exist (`routing.py` lines 907-912) and still returns success.
- IPC routing is `kipy` item creation: `Track()` then `board.begin_commit(); board.create_items(track); board.push_commit(commit, "Added track")` (`python/kicad_api/ipc_backend.py` lines 1340-1365). The IPC layer map for tracks holds only F.Cu, B.Cu, In1.Cu, In2.Cu and defaults silently to F.Cu (lines 1346-1352).
- A search of the fetched sources and docs for "push and shove", "shove", "interactive router", "PNS" found no router invocation. Only hit: `docs/GUI_DRIVER_SPEC.md` line 76, an optional `kicad_run_action_plugin`.
- `docs/IPC_BACKEND_STATUS.md` (dated 2026-03-21) lists 23 commands with IPC handlers (lines 38-60), calls the feature "experimental" (line 14), and requires KiCad 9.0+ running with the IPC server enabled and a board open (lines 122-124). It records that IPC footprint updates lose data inside KiCad (item 7, lines 230-241, citing kicad#25859 and kicad#26112).

---

# Consolidated report

All facts are from commit `2e0ae6c` unless a different source is named. "L" means line number in the named file.

## 1. What it is

| Item | Finding | Evidence |
|---|---|---|
| Kind | MCP server over stdio | `src/index.ts` L40 "KiCAD MCP server started with STDIO transport"; `src/server.ts` L6 `StdioServerTransport` |
| Architecture | A Node/TypeScript front end spawns a long-lived Python worker and sends it JSON commands | `src/server.ts` L683 `spawn(this.pythonExecutable, [this.kicadScriptPath], ...)`; `docs/IPC_BACKEND_STATUS.md` L191-216 |
| Tools | README claims 261 tools in 21 categories | `README.md` L46-47 |
| Prompts | 20 MCP prompts registered in `src/prompts/` (routing 5, design 7, component 6, footprint 2, plus template helper) | `src/prompts/routing.ts`, `design.ts`; prompt-name grep of `component.ts`, `footprint.ts` |
| Skills | None. No SKILL.md, CLAUDE.md, AGENTS.md or `.claude` directory in the tree | Tree search, sources-log row 31 |
| Languages (bytes) | Python 5161028; TypeScript 746324; PowerShell 45666; Shell 35447; JavaScript 28577 | `gh api .../languages` |
| Size | 537 files; `python/kicad_interface.py` alone is 7409 lines; `python/commands/routing.py` 3039 lines; `python/commands/freerouting.py` 2251 lines | Tree listing; `wc -l` on fetched files |
| Node dependencies | `@modelcontextprotocol/sdk`, `dotenv`, `express`, `zod` | `package.json` L42-47 |
| Python dependencies | `kicad-python>=0.5.0`, `sexpdata`, `kicad-skip`, `Pillow`, `pymupdf`, `cairosvg`, `colorlog`, `pydantic`, `requests`, `python-dotenv` | `requirements.txt` |
| Install | `git clone --branch stable`, `npm install`, `pip3 install -r requirements.txt`, `npm run build`; then register `node dist/index.js` with the MCP client. No npm or PyPI package was found | `README.md` L1173-1178 |
| Install script risk | `scripts/install-linux.sh` adds `ppa:kicad/kicad-9.0-releases` and installs KiCad only when no `kicad` command exists; it also pipes NodeSource's setup script into `sudo bash` | `scripts/install-linux.sh` L57-66, L88-95 |
| Needs KiCad GUI | No for the SWIG path (file-based). Yes for the IPC path: KiCad running, IPC server enabled, board open | `docs/IPC_BACKEND_STATUS.md` L24-30, L122-124 |
| Needs for autorouting | A Freerouting JAR supplied by the user, plus Java 21+ (25 for Freerouting 2.4.x) or Docker/Podman | `docs/FREEROUTING_GUIDE.md` L26-66 |

## 2. Routing

"Routing" means two separate things here. Neither is KiCad's interactive router.

**(a) Primitive track and via commands that the AI must plan.** `route_trace` creates one segment between two coordinates:

```python
track = pcbnew.PCB_TRACK(self.board)
track.SetStart(start_point)
track.SetEnd(end_point)
track.SetLayer(layer_id)
...
self.board.Add(track)
```
(`python/commands/routing.py` L895-915.) `route_pad_to_pad` reads the two pad positions and calls `route_trace` once (same side) or twice with one via (opposite sides) (L755-831). There is no obstacle search and no clearance check in either function. The IPC variant is the same primitive through `kipy`:

```python
commit = board.begin_commit()
board.create_items(track)
board.push_commit(commit, "Added track")
```
(`python/kicad_api/ipc_backend.py` L1363-1365.) The README phrase "20+ commands now support IPC including routing" (L732) refers to these item-creation calls; the map is `IPC_CAPABLE_COMMANDS` in `python/kicad_interface.py` L869-902 (27 entries).

**(b) A Freerouting wrapper.** `autoroute` exports Specctra DSN with `pcbnew.ExportSpecctraDSN` (`freerouting.py` L1584), post-processes the DSN text, runs `java -jar freerouting.jar -de ... -do ... --gui.enabled=false -mp N` or the same inside `docker run --rm -v <jar>:ro -v <staging dir>:/work eclipse-temurin:<N>-jre` (L1014-1053), imports with `pcbnew.ImportSpecctraSES` (L1895), and saves the board (L1926). This path uses SWIG `pcbnew`, not the IPC API.

**Push-and-shove through IPC:** not present. A grep of the fetched sources and docs for "shove", "interactive router", "PNS" found no router call (sources-log row 13). Whether KiCad's IPC API exposes the router at all is UNVERIFIED; a web search did not settle it (row 33).

**Keeping existing tracks fixed.** The code documents the KiCad behavior it depends on:

> "ImportSpecctraSES removes the board's unlocked tracks and adds the session's wires, but keeps locked ones (checked on KiCad 10.0.8: tracks, vias and arcs stay, with their UUIDs)." (`freerouting.py` L421-423)

What the tool does with that:

| Case | Behavior | Evidence |
|---|---|---|
| Nets left out with `routeNets` / `excludeNets` | Their `(net ...)` blocks are removed from the DSN; their wires and vias become keepouts; their tracks are locked for the import and the lock flags restored afterwards. They survive as the same objects | `freerouting.py` L209-331, L1892-1899; test `tests/test_autoroute_keeps_left_out_routing.py` L1-11 |
| Nets inside the routing job | Their existing unlocked tracks are removed by the import and replaced by whatever the SES holds. The tool does not lock them | `freerouting.py` L1892 locks only `self._nets_left_out` |
| Tracks the user locked beforehand | Kept by KiCad's import, per the comment above | `freerouting.py` L421-423 |
| Arcs on left-out nets | Exported by KiCad as chords, so the keepout misses the bulge | `freerouting.py` L272-274 |

Consequence for a board with 25 open connections: if any of those connections belongs to a net that is already partly routed, that net must be in the job, and its existing copper then passes through DSN, Freerouting and SES rather than staying untouched. Whether Freerouting leaves such wires geometrically identical, and how KiCad marks them in the DSN (fixed or movable), was not checked: UNVERIFIED.

**DRC afterwards.** `autoroute` does not run DRC. The guide tells the caller to do it ("Run DRC to verify the result", `docs/FREEROUTING_GUIDE.md` L202; "the reply carries a note to check the result with KiCad's DRC", L127). `run_drc` is a separate tool that shells out to `kicad-cli pcb drc` with `--refill-zones` and `--schematic-parity` where supported (`python/commands/design_rules.py` L701-778, L942-956).

**Other behaviors worth knowing:**

| Behavior | Evidence |
|---|---|
| Best-of-N: several Freerouting runs with varied `-mp`, scored by nets routed, best SES imported | `src/tools/freerouting.ts` L22, L50-69 |
| Round holes and Edge.Cuts cut-outs are grown to the copper-to-edge clearance as keepouts | `docs/FREEROUTING_GUIDE.md` L154-157 |
| All outlines of a multi-outline keepout rule area are added to the DSN (KiCad writes only the first) | `freerouting.py` L1196-1200 |
| `.kicad_pro` net classes are applied before export so the DSN is not all Default | `freerouting.py` L1575-1577 |
| SES net names are reconciled with `/`-prefixed board nets to avoid phantom duplicate nets | `freerouting.py` L1167-1175; issue #246 |
| Via drills that KiCad's SES import resets to the net class value are restored from the padstack name | `docs/FREEROUTING_GUIDE.md` L180-188 |
| A failed SES import "has usually already removed the board's unlocked tracks" in memory; nothing is saved | `freerouting.py` L526-530 |
| `signalLayers` and `layerTraceCosts` write a Freerouting rules file | `src/tools/freerouting.ts` L108-119 |
| Multi-threaded Freerouting optimization is forced off in best-of-N because it "is documented to produce clearance violations in some cases" | `freerouting.py` L988-992 |

## 3. Guidance text

Read in full: `src/prompts/routing.ts` (5 prompts), `src/prompts/design.ts` (7 prompts), `docs/FREEROUTING_GUIDE.md`, `docs/PCB_DESIGN_WORKFLOW.md`, `docs/IPC_BACKEND_STATUS.md`. Not read in full: `src/prompts/component.ts`, `src/prompts/footprint.ts`, `docs/ROUTING_TOOLS_REFERENCE.md` (scanned).

| Text | Assessment | Evidence |
|---|---|---|
| `routing_strategy`, `differential_pair_routing`, `high_speed_routing`, `power_distribution`, `via_usage` | Generic checklists of textbook headings. No numbers, no KiCad specifics, no procedure, no mention of DRC, of the server's own tools, or of preserving existing copper | `src/prompts/routing.ts` L40-72, L98-129, L155-187, L213-245, L271-306 |
| "Avoid right-angle bends in traces" under Signal Integrity | Folklore stated as a signal-integrity rule with no frequency qualifier | `routing.ts` L50 |
| "Consider ground plane partitioning" | Vague, and risky advice when given without the return-path caveat | `routing.ts` L59 |
| `pcb_layout_review`, `layer_stackup_planning`, `design_rule_development`, `component_selection_guidance`, `pcb_design_optimization` | Same generic style; lists of considerations without values | `design.ts` (blank-stripped numbering) entries 37-296 |
| `pdn_dc_review` | Specific and disciplined. Forbids invented numbers, names the tools to read copper with, separates IPC-2152 (planes) from IPC-2221 (isolated trace), states "525 mA/mm is 15 A/mm² in 35 µm copper" (arithmetic checks: 0.525 A / 0.035 mm² = 15 A/mm²), and ends "Do not edit the board while reviewing it" | `src/prompts/design.ts`, `pdn_dc_review` prompt |
| `emc_shield_review` | Specific; forbids invented field values; gives `dB = 20·log10(E_old / E_new)` with the sign convention | `src/prompts/design.ts`, `emc_shield_review` prompt |
| `docs/PCB_DESIGN_WORKFLOW.md` | A tool tour for a new LED board. Tip: "Use route_pad_to_pad -- it is faster and more reliable than manual XY coordinate routing". That is poor advice on a dense board, since the tool draws a straight line through whatever lies between the pads | Workflow doc "Tips"; `routing.py` L755-831 |
| `docs/FREEROUTING_GUIDE.md` | Correct and specific as far as checked against the code; the best guidance text in the repository | See section 2 |

Layout-content claims in the two specific prompts (IPC-2152 versus IPC-2221, switch-node advice) were not checked against the standards: UNVERIFIED.

**Worth learning from, whether or not the tool is installed:**

1. Lock the copper that must survive before `ImportSpecctraSES`, then restore the lock flags; the import clears unlocked tracks and keeps locked ones with their UUIDs (`freerouting.py` L418-445).
2. A net removed from the DSN `(network)` makes its existing wires invisible to Freerouting; re-insert them as keepouts or the router crosses them ("79 shorts on a real board", `freerouting.py` L266-268).
3. KiCad exports arcs to DSN as chords (`freerouting.py` L272-274).
4. Strip the SES `(placement ...)` block before import in a headless run (`freerouting.py` L1879-1882).
5. The DSN does not carry `.kicad_dru` custom rules or the `.kicad_pro` minimum track width; KiCad DRC can reject what Freerouting considered legal (`docs/FREEROUTING_GUIDE.md` L115-127).
6. Grow hole and cut-out keepouts to the edge clearance (`docs/FREEROUTING_GUIDE.md` L154-157).
7. Via drill reset on SES import when the padstack drill equals the Default class drill (`docs/FREEROUTING_GUIDE.md` L180-188).
8. Stage DSN/SES in a fresh temporary directory so a stale SES cannot be imported (`freerouting.py` L1497-1503).
9. Run Freerouting single-threaded when comparing attempts (`freerouting.py` L988-992).
10. `kicad-cli` 10.0.8 DRC crashes with SIGSEGV on a creepage rule, per a code comment (`python/commands/design_rules.py` L374-385). UNVERIFIED by us.
11. The review-prompt pattern "this server does not compute X; do not invent X; say which calls you used" (`design.ts`, `pdn_dc_review`).

## 4. KiCad version support

| Question | Finding | Evidence |
|---|---|---|
| Claimed versions | "KiCad versions: 9 and 10" | `README.md` L35 |
| KiCad 10 in CI | Integration job matrix `kicad: ["8.0", "9.0", "10.0"]`, running three real-pcbnew smoke-test files | `.github/workflows/ci.yml` L146, L379 |
| KiCad 10.0.8 specifically | Code comments cite behavior "checked on KiCad 10.0.8"; open issue #590 reports the Python suite passing on macOS with KiCad 10.0.8 | `freerouting.py` L422; `design_rules.py` L374; issue #590 title |
| Board file format 20260206 | The string does not occur in the repository per code search (0 hits). Boards are written by the installed `pcbnew` (`self.board.Save`), so the format is whatever that KiCad writes. Some tools also edit `.kicad_pcb` text directly (for example `set_stackup_layer`) | Sources-log row 24; `freerouting.py` L1292; `kicad_interface.py` L1444-1446 |
| Schematic format | `20260101` is written for KiCad 10 schematics | `README.md` L532; code search (25 hits) |
| KiCad 10 IPC | IPC status doc is dated 2026-03-21 and says "KiCAD Version: 9.0+"; tests exist for KiCad 10 IPC footprint load; `requirements.txt` asks `kicad-python>=0.5.0` while PyPI's latest is 0.9.0 (2026-11-24) | `docs/IPC_BACKEND_STATUS.md` L4-6; `tests/test_ipc_kicad10_footprint_load.py`; PyPI JSON |
| Known IPC data loss | IPC footprint updates drop the pad-to-unit map before KiCad 10.0.8 and pad fabrication properties; "The next save writes the loss to the file" | `docs/IPC_BACKEND_STATUS.md` L230-241; issue #569 |
| Interfaces depended on | pcbnew SWIG bindings (primary); IPC API through `kicad-python` (experimental); `kicad-cli` (DRC, exports); its own S-expression parsing (`sexpdata`, `kicad-skip`, text edits) | `README.md` L37; `requirements.txt`; `design_rules.py` L701-778 |

## 5. Safety

| Question | Finding | Evidence |
|---|---|---|
| Modifies project files in place | Yes. `autoroute` saves the board after import. Every board-mutating SWIG command auto-saves | `freerouting.py` L1926; `kicad_interface.py` L1439-1470 |
| Backups | Auto-save copies the file to `<dir>/.mcp-backups/<name>.<timestamp>` first and keeps 20. The `autoroute` save path (`_save_board`) shows no backup step in the lines read | `kicad_interface.py` L1910-1912, L1975-1989, L486; `freerouting.py` L1284-1298 |
| External-change guard | Auto-save refuses when the on-disk sha256 differs from the one recorded at load | `kicad_interface.py` L1949-1968 |
| Read-only mode | `KICAD_MCP_OPERATING_MODE=readonly` removes all mutating tools; an unrecognized value counts as `readonly` | `README.md` L799-817 |
| Network calls | JLCPCB (API and database download from `cdfer.github.io` and `yaqwsx.github.io`), Digi-Key API, LCSC datasheets. All are tool-triggered part-sourcing features. Code search hits for `requests.get/post` are confined to `jlcsearch.py`, `jlcpcb_downloader.py`, `jlcpcb.py`, `digikey.py` | Sources-log row 18; `jlcpcb_downloader.py` L40-41 |
| Downloads executables | None found in the code read. The Freerouting JAR is fetched by the user with `curl` per the guide. Docker mode pulls `eclipse-temurin:<N>-jre` | `docs/FREEROUTING_GUIDE.md` L28-32, L58 |
| Shell commands from user or file content | Subprocesses use argument lists; code search found 0 `shell=True`, 0 `os.system`, 0 `eval(`. `routerSettings` values are passed to Freerouting as `--router.<name>=<value>` arguments. `src/server.ts` uses `exec`/`execSync` for Python discovery (L210, L449, L504); those call sites were not read in full | Sources-log row 18; `freerouting.py` L1040-1053 |
| Telemetry | None found. Code search: "telemetry" only in `package-lock.json`; "posthog" 0; "sentry" only as a word in `kicad_process.py` | Sources-log row 18 |
| Local listener | Opt-in GUI driver plugin runs inside KiCad on TCP `127.0.0.1:8770` with a session token in a 0600 file; open hardening issue #412 | `gui_driver_plugin/plugins/listener.py` L5, L63, L100; issue #412 |
| Process control | Uses `pgrep`/`ps` and can launch KiCad (`launch_kicad_ui`); `KICAD_AUTO_LAUNCH` defaults to false | `python/utils/kicad_process.py` L94-134, L263-277; `kicad_interface.py` L266 |
| Credentials | JLCPCB and Digi-Key keys only from `.env`, never as tool arguments | `.env.example` |
| Permissions | Runs as the user with full access to the project directory; setup script edits the MCP client config after copying a backup | `setup-linux.sh` L476-485 |
| Security policy | No `SECURITY.md`; no dependabot config under `.github` | Sources-log row 29 |
| License | MIT | `gh api repos/...` `license.spdx_id`; `LICENSE` |

Limit: GitHub code search is an index, not a full grep, and about 5 MB of Python was not read line by line. The safety table is a sample, not an audit.

## 6. Health

| Measure | Value | Evidence |
|---|---|---|
| Repository created | 2025-04-26 | `gh api repos/...` |
| Oldest commit reachable | 2025-10-26 ("Major v2.0 rebuild") | Sources-log row 22. The gap to the creation date is unexplained |
| Total commits on main | 1366 | Link header, row 22 |
| First GitHub release | v2.3.0, 2026-07-03 | `gh api .../releases` |
| Latest release | v2.9.0, 2026-11-12 | same |
| Release count | 12 in 4.3 months | same |
| Last push | 2026-11-24 | `gh api repos/...` |
| Commits since 2026-05-25 | 948 (May 25, Jun 82, Jul 240, Aug 68, Sep 89, Oct 43, Nov 401) | Row 21 |
| Contributors | 60 listed; top: mixelpixx 550, dp-web4 141, Mehanik 129, karu2003 84, Kletternaut 65 | `gh api .../contributors` |
| Issues | 7 open, 131 closed | Search API |
| Pull requests | 11 open, 432 closed | Search API |
| Issues with "IPC" in title | 4, all closed (#36, #223, #553, #569) | Search API |
| Issues mentioning autoroute | 4, all closed (#246, #249, #251, #302) | Search API |
| Issues with "routing" in title | 1 (#30, closed) | Search API |
| Tests | 241 files under `tests/` (Python), 23 under `tests-ts/`; 10 `test_autoroute_*.py` files, `test_freerouting.py` with 40 test functions, 12 `test_ipc_*.py` files | Tree listing; row 27 |
| Test realism | Most Python tests run without KiCad; real-pcbnew tests skip unless `KICAD_USE_REAL_PCBNEW=1`; CI runs three real-pcbnew files on KiCad 8, 9 and 10. The autoroute lock test is in the skip-unless-real group and is not in the CI list at L379 | `tests/test_autoroute_keeps_left_out_routing.py` L19-22; `ci.yml` L379 |
| CI | Build, lint, vitest, black, mypy, pytest with coverage, Docker build; last 8 runs on main all "success" | `ci.yml`; row 26 |
| Stars / forks | 3540 / 479 | `gh api repos/...` |
| Maintainer direction | README leads with Konnect-EDA, a closed-source Rust successor from the same author, and says this repository stays "actively maintained" | `README.md` L5-38 |

## 7. Verdict for our use (judgment, separate from the facts above)

**What it would give beyond calling Freerouting or scripting pcbnew ourselves.** One thing of real value: a Freerouting round trip with about ten already-solved pitfalls (lock-for-import, left-out wiring as keepouts, placement block, net-name reconciliation, via drills, hole keepouts, multi-outline keepouts, net classes, rule files, staging). The manual routing tools add nothing over `pcbnew` scripting; they are the same `PCB_TRACK` calls with less control. There is no push-and-shove access and no obstacle-aware single-net router.

**What it would cost or risk.** (1) It writes the board in place, and it re-serializes the whole board through `pcbnew` on every mutating call, which conflicts with a workflow whose standard is that KiCad re-saves the text unchanged and every change is judged by diff. (2) For partly routed nets it does not keep existing copper fixed; we would have to lock every existing track ourselves first, at which point we are doing the essential step by hand anyway. (3) 261 tools and a 5 MB Python code base are a large surface to trust for a 25-connection job. (4) The install path targets KiCad 9 by default on Linux. (5) IPC write tools have a documented data-loss mode.

**Recommendation.** Do not install it for this job. Drive Freerouting directly from our own `pcbnew` script and copy the techniques listed in section 3, the first being: lock all existing tracks, export DSN, route, import SES, restore lock flags, then `kicad-cli` DRC and a diff proving the pre-existing tracks are unchanged. Reading `python/commands/freerouting.py` as a reference is worth more to us than running it.

| Rating | Level | Basis |
|---|---|---|
| (a) Quality of code | Medium | The Freerouting module is careful and well commented with real-board provenance, but the manual routing tools are naive (straight lines, silent missing-net success at `routing.py` L907-912) and the core is a 7409-line single file. |
| (b) Quality of layout guidance | Low | The five routing prompts are generic checklists with no numbers or procedure; only the Freerouting guide and the two newer review prompts are specific. |
| (c) Safety | Medium | No telemetry, no shell strings and no executable downloads were found, and there are backups, a disk-change guard and a read-only mode, but the default mode saves the design in place and the review was a sample. |
| (d) Maintenance health | High | 948 commits in six months, 12 releases since July 2026, 131 of 138 issues closed and green CI on KiCad 8, 9 and 10, tempered by the maintainer's parallel closed-source successor. |

## UNVERIFIED

1. Whether KiCad's IPC API exposes the interactive router in any form (web search inconclusive).
2. How KiCad 10.0.8 marks existing tracks in an exported DSN (fixed or movable) and whether Freerouting returns in-job existing wires geometrically unchanged.
3. The repository's own claim that `ImportSpecctraSES` keeps locked tracks with UUIDs on KiCad 10.0.8 (their comment and test; not run by us).
4. The claim that `kicad-cli` 10.0.8 DRC crashes on a creepage rule.
5. The README's count of 261 tools.
6. The technical content of `pdn_dc_review` and `emc_shield_review` against IPC-2152/IPC-2221.
7. Whether `kicad-python` 0.9.0 works with this code; the requirement is only `>=0.5.0`.
8. Why the oldest reachable commit (2025-10-26) postdates repository creation (2025-04-26).
9. Absence of telemetry, shell injection and downloads across the code not read (GitHub code search only).

## Not checked

Nothing was installed or run, so no behavior was observed. Not read: `CHANGELOG.md`, `docs/TOOL_INVENTORY.md`, `docs/KNOWN_ISSUES.md`, `docs/ROADMAP.md`, `python/commands/placement_optimizer.py`, all schematic code, Windows and macOS setup scripts, `package-lock.json` (transitive npm dependencies), most test bodies, GitHub Discussions, the `stable` branch (only `main` at `2e0ae6c` was read), and the Konnect-EDA successor.
