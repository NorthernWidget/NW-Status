STATUS: COMPLETE

# mckicad: read-only evaluation (2026-11-25)

Method: reading only. Nothing from the project was installed, imported or run. Sources are listed in `2026-11-25-mckicad-sources-log.md` beside this file. Line numbers refer to the PyPI sdist `mckicad-2026.7.13.tar.gz` unless a line says "forge", which means the publisher's Gitea repository `MCP/kicad-mcp` at commit 240ba78e (2026-10-14).

## Outcome in one paragraph

mckicad is a one-maintainer MCP server, descended from `lamaalrajih/kicad-mcp`, whose PyPI release (2026.7.13) cannot do our job. Its SES importer looks up nets in a `(net N "name")` table that KiCad 10 boards do not have, so on a KiCad 10 board it writes nothing and still reports success. Its `preserve_existing` option is accepted and never used. Its three "routing strategies" are a dictionary whose values mostly reach nothing, and the Freerouting flags it passes are not in Freerouting's documented flag list. The publisher's unreleased forge code fixes the KiCad 10 import but has moved its main path to the publisher's own alpha router (`rpmroute`), with Freerouting as a fallback that is unchanged. The useful part is knowledge, not software: which rules the KiCad DSN export drops, and that locked tracks export as `(type fix)`.

## 1. What it is

| Item | Value | Evidence |
|---|---|---|
| Publisher | Ryan Malloy, ryan@supported.systems | PyPI JSON `info.author_email` |
| License | MIT | PyPI JSON `info.license`; `LICENSE` |
| License copyright line | "Copyright (c) 2025 Lama Al Rajih" | `LICENSE` line 3 |
| Listed homepage | https://git.supported.systems/warehack.ing/mckicad | PyPI JSON `info.project_urls` |
| Listed homepage status | HTTP 404 | `curl`, sources log item 7 |
| Actual source | https://git.supported.systems/MCP/kicad-mcp (Gitea 1.27.3) | forge `pyproject.toml` lines 6-7: `name = "mckicad"`, `version = "2026.07.13"` |
| GitHub repository | none found | `gh search repos mckicad` returned `[]` |
| Upstream ancestor | lamaalrajih/kicad-mcp on GitHub (539 stars, last push 2025-10-17) | `gh repo view`; 59 of 208 forge commits carry that author's name; forge metadata says `fork: False`, so the relation is inferred |
| Language | Python | sdist file list |
| Python required | >=3.12 | `pyproject.toml` line 22 |
| Size, PyPI release | 47 Python files, 15,588 lines | `find src -name '*.py'`, `wc -l` |
| Size, forge | 62 Python files, 19,860 lines | same commands on the forge archive |
| MCP tools, PyPI release | 63 | count of `@mcp.tool` decorators |
| MCP resources, PyPI release | 5 | count of `@mcp.resource` decorators |
| MCP prompts, PyPI release | 4 | count of `@mcp.prompt` decorators |
| Dependencies | fastmcp>=3.1.0, pyyaml>=6.0.3, defusedxml>=0.7.1, kicad-python>=0.5.0, requests>=2.32.5 | PyPI JSON `info.requires_dist` |
| Install | `uvx mckicad` or `pip install mckicad`; console script `mckicad = mckicad.server:main` | `entry_points.txt`; forge `CLAUDE.md` line 128 |
| What runs | a stdio MCP server (`mcp.run(transport="stdio")`) | `server.py` line 69 |
| Wheel versus sdist | `src/mckicad` identical | `diff -rq` printed nothing |

A correction to the working notes below: they say 70 entry points; the decorator count is 63 + 5 + 4 = 72.

Most of the code is schematic work (create, edit, autowire, netlist, ERC). PCB tools are few: 5 IPC tools in `tools/pcb.py` (move, rotate, statistics, connectivity, zone refill), 4 in `tools/drc.py`, 3 in `tools/routing.py`, 4 exports.

The package's internal version string disagrees with its release: `__init__.py` line 3 says `__version__ = "2026.03.03"`.

## 2. Routing

### 2.1 Two code states

| State | Date | Router called first | Fallback | KiCad 10 SES import |
|---|---|---|---|---|
| PyPI 2026.7.13 (what `pip` installs) | 2026-07-13 | `freeroute` CLI if on PATH or in `FREEROUTE_CLI` | Freerouting JAR | broken by reading (section 2.5) |
| Forge 240ba78e (unreleased) | 2026-10-14 | `rpmroute` CLI (same project, renamed 2026-10-07) | Freerouting JAR | fixed (forge `ses_apply.py` lines 105-128) |

`freeroute` and `rpmroute` are the publisher's own "native Python PCB autorouter", which the forge routing guide itself calls alpha: "freeroute is **Alpha**" and "it is **not** at FreeRouting/JAR density parity on dense commercial boards" (forge `docs-site/src/content/docs/guides/routing.md` lines 101-105). `freeroute` is on PyPI with one release (2026.7.14); `rpmroute` is not on PyPI (404).

### 2.2 The advertised strategies

The listing says "Multi-strategy routing (conservative, balanced, aggressive)" and "Technology-specific optimization (standard, HDI, RF, automotive)". The code has this, `tools/routing.py` lines 107-129:

```python
routing_configs: dict[str, dict[str, int | float | bool]] = {
    "conservative": {"via_costs": 30, "start_ripup_costs": 50, "max_iterations": 500,
                     "automatic_neckdown": False, "postroute_optimization": optimization_level != "none"},
    "balanced":     {"via_costs": 50, "start_ripup_costs": 100, "max_iterations": 1000, ...},
    "aggressive":   {"via_costs": 80, "start_ripup_costs": 200, "max_iterations": 2000, ...},
}
```

(Reflowed here to fit; the file has one key per line.) Where each value goes:

| Key | Where it is consumed | Evidence |
|---|---|---|
| `via_costs` | appended to the DSN as the text `(via_costs N)` before the file's last `)` | `utils/freerouting.py` lines 313-327 |
| `max_iterations` | appended to the DSN as the text `(max_iterations N)` | `utils/freerouting.py` lines 316-327 |
| `start_ripup_costs` | nowhere | grep: only definitions |
| `improvement_threshold` | nowhere | grep: only definitions |
| `automatic_neckdown` | JAR flag `-nd true` | `utils/freerouting.py` lines 388-389 |
| `postroute_optimization` | JAR flag `-opt true` | `utils/freerouting.py` lines 391-392 |
| `automatic_layer_dimming` | JAR flag `-ld true` | `utils/freerouting.py` lines 385-386 |

Freerouting's own `docs/command_line_arguments.md` (master, read 2026-11-25) does not list `-ld`, `-nd` or `-opt`. Whether Freerouting accepts the two appended DSN tokens or the three flags is UNVERIFIED, since nothing was run. When the `freeroute` CLI is found, none of the strategy values are passed at all: the call is `[freeroute_cli, "-de", dsn_path, "-do", ses_path]` (`utils/freerouting.py` line 439).

The "technology" profiles (standard, HDI, RF, automotive) exist only as tables of manufacturing limits in `tools/drc.py` lines 25-92. They are not connected to routing.

`analyze_routing_quality` returns constants for three of its categories. `_analyze_thermal_aspects` returns `"heat_dissipation": "good"` and `_analyze_manufacturability` returns `"manufacturability_rating": "good"` for any input (`tools/routing.py` lines 322-337), and the score is `75 + completion * 0.25` (lines 340-346).

### 2.3 Freerouting version and how it is obtained

User-supplied. Nothing is bundled or downloaded. The JAR is searched for at fixed paths (`utils/freerouting.py` lines 157-165):

```python
common_paths = [
    "freerouting.jar",
    "freerouting-1.9.0.jar",
    "/usr/local/bin/freerouting.jar",
    "/opt/freerouting/freerouting.jar",
    os.path.expanduser("~/freerouting.jar"),
    os.path.expanduser("~/bin/freerouting.jar"),
    os.path.expanduser("~/Downloads/freerouting.jar")
]
```

The only version named is 1.9.0. Freerouting's latest release is v2.5.0 of 2026-10-05 (`gh api repos/freerouting/freerouting/releases/latest`). `CLAUDE.md` documents a `FREEROUTING_JAR_PATH` variable; neither code state reads it (grep, 0 hits). No Docker path exists.

The JAR is called with `-do <directory>` (`utils/freerouting.py` line 381). Freerouting documents `-do [design output file]`, with the format taken from the file extension. Result of passing a directory: UNVERIFIED.

### 2.4 Board export

Specctra DSN through KiCad's `pcbnew` SWIG module, run in a subprocess of whichever Python can `import pcbnew` (`utils/freerouting.py` lines 263-277):

```python
script = (
    "import sys, pcbnew\n"
    "board = pcbnew.LoadBoard(sys.argv[1])\n"
    "ok = pcbnew.ExportSpecctraDSN(board, sys.argv[2])\n"
    "sys.exit(0 if ok else 1)\n"
)
```

The comment at line 51 says KiCad 10's `kicad-cli` has no Specctra subcommands. Local `kicad-cli` 10.0.8 agrees: `pcb export` lists no Specctra entry. Neither `kicad-cli` nor the IPC API is used for export.

The forge code adds DSN post-processing that the PyPI release lacks: keepouts for footprint copper graphics such as net-tie polygons (`utils/dsn_keepouts.py`), pad clearance overrides and clearances from unplated holes (`utils/dsn_pad_clearance.py`), rule-area kinds, plane clipping, and the copper-to-edge clearance read from the `.kicad_pro` (forge `utils/freerouting.py` lines 133-140).

### 2.5 Keeping existing tracks fixed

Not implemented in either state. The tool advertises it (`tools/routing.py` lines 84-85: "When True, existing routed traces are kept and only unrouted nets are processed") and passes the flag down, but `route_board_complete` never reads it. Grep for `preserve_existing` finds the signature and the docstring only (PyPI `utils/freerouting.py` lines 512 and 520; forge lines 836 and 844).

What KiCad itself does, from KiCad's 10.0 branch source, matters more for us:

```cpp
if( track->IsLocked() )
    wire->m_wire_type = T_fix;    // tracks with fix property are not returned in .ses files
else
    wire->m_wire_type = T_route;  // could be T_protect
```

(`pcbnew/specctra_import_export/specctra_export.cpp` lines 1619-1622; vias the same at lines 1673-1676.) An unlocked track is exported as `route`, which a router is free to change. A locked track is exported as `fix`. mckicad does not lock anything before export.

### 2.6 Routing only selected nets

Not available. No tool parameter, DSN edit or router flag selects nets in either state. Freerouting's own nearest control is by net class: `--router.autorouter.ignore_net_classes=GND,VCC` (Freerouting `docs/command_line_arguments.md` lines 105-107).

### 2.7 Import of results

Own text applier, `utils/ses_apply.py`, in place on the `.kicad_pcb`, after a copy to `<board>.kicad_pcb.backup.<epoch seconds>` (`utils/freerouting.py` lines 481-489). It parses the SES, scales and Y-flips coordinates, and splices `(segment ...)` and `(via ...)` nodes before the board's closing parenthesis (lines 289-301). It deletes nothing. Vias are always written with layers `F.Cu` and `B.Cu` (line 270).

Two defects in the PyPI release, both found by reading and both acknowledged by later forge commits:

1. KiCad 10 boards. The applier maps net names to numbers from top-level `(net N "name")` entries (lines 104-115) and writes `(net <number>)` into each new segment. Our KiCad 10.0.8 boards have no such entries: `Okapi.kicad_pcb` and `Margay.kicad_pcb` (file version 20260206) show 0 matches and use `(net "GND")`. Every SES net then goes to `unknown_nets` (lines 246-249), the file is rewritten unchanged, `import_ses_to_kicad` returns `True` (line 502), and the tool returns "Automated routing completed successfully". Forge commit 4a1ebe52 (2026-09-26) is titled "Apply SES to KiCad 10 boards, and fail when nothing reaches the board".
2. Duplicate copper. The PyPI applier appends every wire in the SES. The forge version adds a check with this comment: "a router that writes the board's own wiring back into its session (the FreeRouting JAR does) would otherwise stack it on itself" (forge `utils/ses_apply.py` lines 235-238; commit 7fe06ca6, 2026-09-29).

KiCad's own importer, for comparison, deletes all tracks and vias and re-adds the locked ones (`specctra_import.cpp` lines 377-404).

### 2.8 DRC afterwards

Not run by the routing tool. `route_board_complete` (lines 508-587) exports, routes, imports, and then asks a running KiCad over IPC for "connectivity". That figure counts a net as routed when any track carries its name (`utils/ipc_client.py` lines 438-452), so a half-routed net counts as routed. `run_drc_check` is a separate tool that calls `kicad-cli pcb drc --format json` (`tools/drc.py` lines 279-288); the forge version adds `--severity-all` (forge `tools/drc.py` line 286).

## 3. Guidance text

### 3.1 Shipped in the PyPI release

Four MCP prompts, 45 lines in all (`prompts/templates.py`). The PCB one in full:

> Analyze the KiCad PCB project at {project_path} for design issues. Check for: DRC violations, unrouted nets, component placement problems, signal integrity concerns, and manufacturing constraints.

This is generic. There is no skill file and no layout or routing guidance in the sdist; `pyproject.toml` lines 40-56 exclude `CLAUDE.md`, `docs/` and `tests/` from it. The README is marketing copy with placeholder links (`github.com/your-org/mckicad`, `support@your-org.com`) and is byte-identical on the forge.

### 3.2 On the forge only

`docs/placement_guide.md` (136 lines, read in full) is specific and measured. Its content:

- A pre-route check: join each net's pad centers with a minimum spanning tree, total the length, and divide by the board outline's bounding-box area to get mm/cm2. The tree is a lower bound on the copper a net needs.
- A calibration table of 17 boards with routed results, and the reading "Every board above about 50 mm/cm2 was hard to route. Treat that as a warning, not a verdict."
- A `far_passives` list: two-pad parts more than 5 mm from the nearest pad of a three-or-more-pad part on a shared net. "move those parts beside the pins they serve, then run the check again."
- A worked example in which re-placement cut the spanning tree 28 % and open connections about 30 %, with the caveat that the runs did not all use the same router settings.

Assessment: correct in its geometry and honest about its reach. Its calibration comes from one author's boards and that author's own router, so the 50 mm/cm2 line is not a Freerouting result. It is about placement before routing and says nothing about finishing 25 connections on a board whose placement and tracks are frozen.

`docs-site/src/content/docs/guides/routing.md` (139 lines, read in full) is accurate about the pipeline's limits but stale against its own code: it says `freeroute` and a 300 s default timeout where the code says `rpmroute` and 600 s per round (forge `utils/freerouting.py` line 126). One point to weigh: its router "drops the net rather than route it into a violation" (line 77). One limit it states plainly: pads meant to connect through a copper zone inside a no-tracks area stay unconnected, because the router "does not yet treat zones as copper of their net" (line 131).

Nothing in either document covers trace width choice, return paths, decoupling layout, differential pairs or two-layer routing practice.

### 3.3 Worth learning from

1. Lock every existing track and via before DSN export. KiCad then writes them as `(type fix)`, and its exporter comment says such tracks "are not returned in .ses files" (section 2.5). This is the mechanism for our "every existing track stays where it is" requirement, and it is KiCad's, not mckicad's.
2. Append, do not replace. An SES applier that only adds `(segment)` and `(via)` nodes leaves the rest of the board file untouched, where KiCad's importer deletes and re-creates tracks. Skip any SES segment that matches existing copper on the same net and layer within 1 µm (forge `ses_apply.py` lines 235-281).
3. Fail loudly when zero SES nets match the board (forge `utils/freerouting.py` lines 820-825).
4. The KiCad DSN export leaves things out: footprint copper graphics such as net-tie polygons, pad clearance overrides, unplated-hole clearance, copper-to-edge clearance. Freerouting's own document says the same for custom rules, minimum track width, edge and hole clearance and zone clearance, and describes passing KiCad files alongside the DSN: `-de myboard.dsn+myboard.kicad_pro+myboard.kicad_dru+myboard.kicad_pcb`. Whether that input form is in the released v2.5.0 JAR or only on master: UNVERIFIED.
5. SES coordinates: mm = value x unit / resolution, with Y negated (`ses_apply.py` lines 13-18).
6. The spanning-tree density figure and the far-passives list as a cheap placement check.
7. For a GUI workflow, the forge plugin adds tracks through the IPC API inside one commit (`board.begin_commit`, `board.create_items`, `board.push_commit`), so one undo removes the whole route (forge `kicad_plugin/route_action.py` lines 148-155).
8. Freerouting collects "anonymous analytics data" unless `--usage_and_diagnostic_data.disable_analytics=true` is passed (Freerouting `docs/command_line_arguments.md` lines 176-177). mckicad does not pass it.

## 4. KiCad version support

| Interface | Used for | Evidence |
|---|---|---|
| `pcbnew` SWIG bindings | DSN export only, in a subprocess | `utils/freerouting.py` lines 263-277 |
| IPC API through `kicad-python` (`kipy`) | move and rotate footprints, statistics, connectivity, zone refill; needs KiCad running | `utils/ipc_client.py` lines 13-17 |
| `kicad-cli` | DRC, ERC, netlist, Gerber, drill, PDF, SVG, BOM | `tools/drc.py`, `tools/export.py`, `tools/schematic_analysis.py` |
| Own s-expression parsing | schematics, and the SES-to-board applier | `utils/sexp_tree.py`, `utils/sexp_parser.py`, `utils/sch_document.py`, `utils/ses_apply.py` |

KiCad 10 is named in comments and in the library search order (`utils/lib_resolver.py` line 126: `("10.0", "9.0", "8.0", "7.0")`). The PyPI release does not work on KiCad 10 boards for routing import (section 2.7), and it writes new schematics as `(version 20250114)` with `generator_version "9.0"` (`utils/sch_document.py` lines 793-795). The forge fixes both (commits 4a1ebe52 and aac1af8a). Compatibility of `kicad-python>=0.5.0` with KiCad 10.0.8: UNVERIFIED.

## 5. Safety

| Question | Finding | Evidence |
|---|---|---|
| Modifies project files in place | yes: the `.kicad_pcb` on routing, `.kicad_sch` on schematic edits | `utils/freerouting.py` line 489; `utils/sch_document.py` |
| Backup before board write | yes: `<board>.backup.<epoch>` beside the board, never cleaned up | `utils/freerouting.py` lines 482-486 |
| Network calls | none found; `requests` is a declared dependency that no file imports | grep over `src/` |
| Downloads executables | no | grep over `src/` |
| Telemetry | none found in mckicad | grep over `src/` |
| Telemetry in what it launches | Freerouting's analytics are left on | section 3.3 item 8 |
| Shell commands | no `shell=True`, `os.system`, `eval` or `exec`; all `subprocess.run` calls take argument lists | grep over `src/` |
| Executables it starts | `java -jar <jar>`, `freeroute`, `python3 -c ...`, `kicad-cli`, `xdg-open <project>` | `utils/freerouting.py`; `utils/kicad_utils.py` lines 118-129 |
| Which JAR runs | the first found, including a relative `freerouting.jar` in the server's working directory and `~/Downloads/freerouting.jar` | `utils/freerouting.py` lines 157-165 |
| Path limits | a validator restricts some `kicad-cli` and schematic calls to trusted roots; the routing path does not use it | `utils/secure_subprocess.py` lines 75-90; `utils/freerouting.py` |
| Permissions | the user's own; no elevation | reading |
| License | MIT | `LICENSE` |

Forge only: `install_kicad_plugin` writes a launcher script and `plugin.json` into `~/.local/share/kicad/10.0/plugins/mckicad-autoroute/` and marks it executable (forge `kicad_plugin/install.py` lines 124-136).

Mismatches between listing and code:

| Listing claim | Code |
|---|---|
| "FreeRouting integration ... Multi-strategy routing" | three dictionaries; most values unused; the first-choice router is not Freerouting |
| "Technology-specific optimization (standard, HDI, RF, automotive)" | constraint tables in the DRC tool; not connected to routing |
| "Running DRC validation - 0 violations found" after routing | routing does not run DRC |
| tools `automate_complete_design`, `optimize_component_placement`, `create_outlet_tester_complete`, decorator `register_pattern` | 0 hits in `src/` |
| "Thermal-aware placement", "Signal integrity analysis" | functions that return fixed strings (`tools/routing.py` lines 308-337) |
| links to docs, Discord, GitHub | placeholders (`your-org`) |

The main safety risk is not malice. It is a tool that reports success while writing nothing, or that appends copper on top of existing copper, on a board we care about.

## 6. Health

| Measure | Value | Evidence |
|---|---|---|
| First PyPI release | 2026-07-11 (2026.7.11) | PyPI JSON `releases` |
| Latest PyPI release | 2026-07-13 (2026.7.13) | PyPI JSON `releases` |
| PyPI releases | 2 | PyPI JSON `releases` |
| PyPI downloads, last month | 33 | pypistats recent API |
| First commit on forge | 2025-03-20 | Gitea commits API |
| Latest commit on forge | 2026-10-14 | Gitea commits API |
| Commits on forge | 208 | `x-total-count` header |
| Commits since 2026-05-25 | 78 | tally of commit dates |
| Distinct commit authors ("Lama" and "Lama Al Rajih" counted as one) | 5 | tally |
| Commits by Ryan Malloy | 143 | tally |
| Authors in the last 50 commits | 1 | tally |
| Open issues on forge | 0 | `x-total-count` header |
| Closed issues on forge | 0 | `x-total-count` header |
| Stars on forge | 0 | Gitea repo API |
| Forks on forge | 0 | Gitea repo API |
| Test files on forge | 36 | `find tests -name 'test_*.py'` |
| Test functions on forge | 724 | grep for `def test_` |
| Tests in the PyPI sdist | 0 | excluded by `pyproject.toml` |

CI: `.github/workflows/ci.yml` lints and tests a directory `kicad_mcp/` that is not in the tree, and tests Python 3.10 and 3.11 against a package that requires 3.12. It is the upstream project's workflow, unchanged. Whether any CI runs on the forge: UNVERIFIED.

The forge is ahead of PyPI by three months and by the fixes that matter here. Activity is high but from one person, with 10 of 208 commits carrying a `Co-Authored-By: Claude` trailer.

## 7. Verdict for our use

This section is judgment. The facts are above.

What it would give us beyond calling Freerouting ourselves: from the PyPI release, nothing that works on a KiCad 10 board. From the forge code, a DSN post-processor and an append-only SES applier, both of which are a few hundred lines that we could write against our own boards and check with `kicad-cli` DRC, and both of which already exist in our workflow in a different form (text edits judged by DRC).

What it would cost or risk: a 63-tool MCP server and five unpinned dependencies to obtain one function; a board file rewritten in place by a tool whose success flag is not trustworthy in the released version; no way to hold existing tracks or to choose nets; a first-choice router that is the publisher's own alpha project.

Recommendation: do not install it. Drive Freerouting directly. Lock all existing tracks and vias with `pcbnew` before `ExportSpecctraDSN`, run a current Freerouting JAR with analytics disabled, add only new copper to the board, and let `kicad-cli pcb drc` judge the result.

| Rating | Level | Basis |
|---|---|---|
| (a) Quality of code | low | The released routing path has a dead `preserve_existing` parameter, undocumented Freerouting flags, placeholder analysis functions and a KiCad 10 import that writes nothing and reports success; the forge code is better (medium) but is not what installs. |
| (b) Quality of layout guidance | low | The release ships four generic prompts and no layout guidance; the one specific document (placement check) is forge-only and concerns placement, not routing. |
| (c) Safety | medium | No network code, telemetry or shell use was found and the license is MIT, but it rewrites the board in place, can report a no-op as success, and will run a JAR found in the working directory or `~/Downloads` with Freerouting's analytics on. |
| (d) Maintenance health | low | One active maintainer, 0 stars and 0 issues, 33 downloads last month, a dead homepage link, and a PyPI release three months behind the fixes on the forge. |

## UNVERIFIED

1. That the PyPI release writes nothing on a KiCad 10 board and reports success. Deduced from the source and from the net syntax of two local boards; not executed.
2. What Freerouting does when given `-ld true`, `-nd true`, `-opt true`, a directory after `-do`, or a DSN with `(via_costs N)` and `(max_iterations N)` appended.
3. The project's claims that `pcbnew.ExportSpecctraDSN` runs headless and that `pcbnew.ImportSpecctraSES` needs a GUI display (comments at `utils/freerouting.py` lines 51-53 and 467-469).
4. Whether Freerouting v2.5.0 as released accepts `-de board.dsn+board.kicad_pro+...`; the document read is from master.
5. Whether the Freerouting JAR returns unlocked existing wiring unchanged, moved, or removed in its SES. The forge comment says it writes the board's wiring back; the rest is not known.
6. Compatibility of `kicad-python>=0.5.0` with KiCad 10.0.8.
7. Whether CI runs on the forge.
8. Which forge commit the PyPI 2026.7.13 upload was built from.
9. The fork relation to `lamaalrajih/kicad-mcp`: inferred from the LICENSE line, commit authors and first-commit date; the forge marks the repository as not a fork.
10. Total downloads; only the pypistats "recent" figures were read.

## Not checked

- `rpmroute` and `freeroute` source code. Only repository metadata was read (129 commits, 0 stars), so their quality and safety are not assessed here.
- The PyPI 2026.7.11 release.
- Third-party discussion or reviews: no web search tool was available in this run.
- Schematic tools in depth. They were counted and skimmed, not reviewed.
- Any runtime behavior at all.

---

## Appendix: working notes as recorded during the read


## Working notes (confirmed so far; final report replaces this section at the end)

- PyPI JSON: name mckicad, version 2026.7.13, author "Ryan Malloy <ryan@supported.systems>", license MIT, homepage https://git.supported.systems/warehack.ing/mckicad (self-hosted forge, not GitHub). Two releases only: 2026.7.11 (uploaded 2026-07-11T23:30) and 2026.7.13 (2026-07-13T07:50). requires_dist: defusedxml>=0.7.1, fastmcp>=3.1.0, kicad-python>=0.5.0, pyyaml>=6.0.3, requests>=2.32.5. Python >=3.12.
- sdist: 56 files, 16,974 lines total by `wc -l` including README and PKG-INFO. pyproject excludes tests/, docs/, .github/ and CLAUDE.md from the sdist (pyproject.toml lines 40-56).
- Routing: `tools/routing.py` exposes 3 MCP tools: check_routing_capability, route_pcb_automatically, analyze_routing_quality.
- Strategies: a dict of three parameter sets (routing.py lines 107-129). Only `via_costs` and `max_iterations` reach the DSN, as text appended before the final paren (freerouting.py lines 298-335). `start_ripup_costs` is never consumed. JAR flags built are `-de`, `-do`, `-ld true`, `-nd true`, `-opt true` (freerouting.py lines 377-392).
- `preserve_existing` is accepted by route_board_complete (freerouting.py line 512) and never referenced in its body (lines 525-587).
- DSN export: subprocess of a Python that can `import pcbnew`, running `pcbnew.ExportSpecctraDSN` (freerouting.py lines 263-277).
- Freerouting: not bundled, not downloaded. Looks for `freeroute` on PATH or `FREEROUTE_CLI` first (lines 29-38), else a JAR at fixed paths including `freerouting-1.9.0.jar`, `~/Downloads/freerouting.jar` (lines 157-165).
- SES import: own parser, `utils/ses_apply.py`, appends `(segment ...)` and `(via ...)` before the closing paren of the .kicad_pcb, in place, after copying to `<board>.backup.<epoch>` (freerouting.py lines 481-489). Net numbers looked up from top-level `(net N "name")` (ses_apply.py lines 104-115). Vias always F.Cu/B.Cu (line 270).
- No DRC call anywhere in route_board_complete (lines 508-587).
- Prompts shipped: 4 MCP prompts in `prompts/templates.py` (45 lines total): debug_pcb, analyze_bom, design_circuit, debug_schematic. No skill file, no layout or routing guidance document in the sdist. CLAUDE.md and docs/ are excluded from the sdist by pyproject.
- 70 decorated MCP entry points (tools + resources + prompts) by grep. README-named tools `automate_complete_design`, `optimize_component_placement`, `create_outlet_tester_complete` and `register_pattern` have 0 hits in `src/`.
- No network code: no import of requests, urllib, httpx, aiohttp in `src/`; no telemetry strings. `requests` and `pyyaml` are declared dependencies with no import found by grep.
- `shell=True`, `os.system`, `eval(`, `exec(`, `pickle`: 0 hits.
- IPC `check_connectivity` counts a net as routed when any track carries its name (ipc_client.py lines 438-452), so a partly routed net reports as routed.
- `run_drc_check` is a separate tool using `kicad-cli pcb drc --format json` (drc.py lines 279-288). It does not pass `--schematic-parity` or `--severity-all`.
- `__init__.py` says `__version__ = "2026.03.03"` while the package version is 2026.07.13.
- SOURCE LOCATION: the PyPI Homepage URL returns 404. The live source is `https://git.supported.systems/MCP/kicad-mcp` (Gitea, redirects to forge.warehack.ing), whose pyproject names the package mckicad at the same version string 2026.07.13. Its head commit 240ba78e is dated 2026-10-14; PyPI's latest upload is 2026-07-13. So TWO code states exist: (A) what pip installs, (B) forge main, three months newer and never published to PyPI.
- Forge main commit log (last 50, all by Ryan Malloy) includes "Apply SES to KiCad 10 boards, and fail when nothing reaches the board" (2026-09-26), "ses_apply: don't add copper the session repeats from the board" (2026-09-29), "Route with freeroute's exact engine" (2026-09-27), "Find the router as rpmroute" (2026-10-07). These are fixes that the PyPI release lacks.
- Forge counts: 208 commits, 0 open issues, 0 closed issues, 0 stars, 0 forks, 1 tag.
- Forge main sizes: src 19,860 lines of Python; tests 11,350 lines in 36 test files, 724 test functions by grep; docs/ 13 guides; `.github/workflows/ci.yml` present.
- Forge main routing: primary router is `rpmroute` (the publisher's own "native Python" autorouter, formerly `freeroute`), invoked as a subprocess with `-de`/`-do` and `--engine exact|room|grid`; the Freerouting JAR is the fallback, with the same three flags as the PyPI release (forge freerouting.py lines 604-676). `preserve_existing` is still never used (grep: only the signature and docstring, lines 836 and 844).
- Forge main ships a KiCad 10 IPC plugin (`kicad_plugin/route_action.py`) that reads the open board with `Board.get_as_string`, routes a temporary copy, and adds tracks in one commit through `board.create_items` (lines 114-155).
- Guidance text on forge only (excluded from the PyPI sdist): `docs/placement_guide.md` (136 lines) and `docs-site/.../guides/routing.md` (139 lines). The routing guide still says "freeroute" and `timeout_seconds` default 300, while the code says rpmroute and 600 s per round (freerouting.py line 126).
- `CLAUDE.md` documents `FREEROUTING_JAR_PATH`; neither code state reads it (grep 0 hits).
- `.github/workflows/ci.yml` lints and tests `kicad_mcp/`, a directory that does not exist in the tree (source is `src/mckicad/`), and tests Python 3.10 and 3.11 while pyproject requires >=3.12. Whether any CI runs on the forge: UNVERIFIED.
- KiCad 10 and the PyPI release: local KiCad 10.0.8 boards carry no `(net N "name")` table (0 matches in Okapi.kicad_pcb and Margay.kicad_pcb, version 20260206); nets are `(net "GND")`. PyPI `ses_apply.build_net_map` (lines 104-115) reads only that table, so by reading the code every SES net lands in `unknown_nets`, `_write_board` rewrites the file unchanged (lines 298-301), `import_ses_to_kicad` returns True (freerouting.py line 502) and the tool reports "Automated routing completed successfully". Not executed; deduced from source. The forge commit "Apply SES to KiCad 10 boards, and fail when nothing reaches the board" (2026-09-26) and forge ses_apply.py lines 105-128 fix exactly this.
- Duplicate copper in the PyPI release: forge ses_apply.py lines 235-238 comment that "a router that writes the board's own wiring back into its session (the FreeRouting JAR does) would otherwise stack it on itself". The PyPI applier has no such check (it appends every wire in the SES, lines 253-258).
- Freerouting flags: Freerouting's `docs/command_line_arguments.md` (master, read 2026-11-25) documents `-de`, `-do [design output file]`, `-mp`, `-mt`, `-oit`, `-inc`, `-is`, `-l`, `-host`, `-da`, `-dl`, `-ll`, `-dct`, `-dr`, `-di`, `-drc`, `-help` and `--router.*` settings. `-ld`, `-nd` and `-opt`, which mckicad passes, do not appear in it. mckicad passes a directory to `-do`; the document says `-do` takes a file whose extension sets the format. Behavior of Freerouting when given these: UNVERIFIED (not run).
- Freerouting itself collects "anonymous analytics data" unless `--usage_and_diagnostic_data.disable_analytics=true` (or deprecated `-da`) is given (command_line_arguments.md lines 176-180). mckicad's JAR command does not pass it.
- Freerouting latest release is v2.5.0 (2026-10-05); mckicad searches for `freerouting.jar` or `freerouting-1.9.0.jar`.
- Local `kicad-cli` 10.0.8 has no Specctra export subcommand, which agrees with the tool's comment at freerouting.py line 51.
