STATUS: COMPLETE

# mcp-server-kicad: read-only evaluation (2026-11-25)

Subject: PyPI `mcp-server-kicad` 0.21.1, source https://github.com/ProductOfAmerica/mcp-server-kicad, read at commit f972bfb2d340eeb6b7e5d8a95881e88059d5a494 (HEAD of `main`, 2026-10-23). Nothing was installed, cloned or executed. Every file was read through `gh api .../contents/PATH`. The companion file `2026-11-25-mcp-server-kicad-sources-log.md` lists every call.

Paths below are relative to that repository unless a different repository is named. "KiCad source" means KiCad/kicad-source-mirror at tag 10.0.7.

## Short answer

Do not install it for the routing job. Its `autoroute_pcb` tool is a thin, careful wrapper around a whole-board Freerouting run. It has no option to keep existing tracks fixed and no option to route selected nets. KiCad's own Specctra import deletes every unlocked track, and the tool locks nothing. Its Claude Code plugin also installs a hook that blocks Read, Write and Edit on every KiCad file, which would disable the text workflow the group uses today. The author put the project in maintenance mode in October 2026 after measuring that plain Claude Code with `kicad-cli` did better than the plugin. The code is worth reading as a recipe for driving Freerouting directly.

## 1. What it is

| Item | Value | Evidence |
|---|---|---|
| Package | mcp-server-kicad 0.21.1 | PyPI JSON API |
| Summary | "Byte-preserving MCP servers for KiCad: schematic capture, PCB layout, ERC, DRC, and manufacturing exports" | PyPI JSON API |
| Language | Python (5,611,503 bytes) | `gh api repos/.../languages` |
| Other language | Shell (773 bytes) | `gh api repos/.../languages` |
| Package source files | 14 `.py` files | git tree, `mcp_server_kicad/` |
| Package source size | 837,273 bytes | git tree |
| Largest module | `pcb.py`, 5,747 lines | file read |
| Test files | 115 `.py` files under `tests/` | git tree |
| Test size | 2,969,713 bytes | git tree |
| Tool count | 109 | README.md:126, server.py:42 |
| Python floor | 3.11 | pyproject.toml:6 |
| Runtime dependency 1 | `mcp>=2.0.0,<3.0.0` | pyproject.toml:26 |
| Runtime dependency 2 | `typing-extensions>=4.6` | pyproject.toml:31 |
| License | GPL-3.0-or-later (MIT through 0.20.1) | NOTICE, README.md:538 |

Components:

| Component | Path | What it is |
|---|---|---|
| Unified MCP server | `mcp_server_kicad/server.py` | Merges five servers into one `kicad` server over stdio |
| Schematic server | `mcp_server_kicad/schematic.py` | 42 tools (README.md:138) |
| PCB server | `mcp_server_kicad/pcb.py` | 34 tools, including `autoroute_pcb` (README.md:139) |
| Project server | `mcp_server_kicad/project.py` | 24 tools (README.md:140) |
| Symbol server | `mcp_server_kicad/symbol.py` | 5 tools (README.md:141) |
| Footprint server | `mcp_server_kicad/footprint.py` | 4 tools (README.md:142) |
| Own parser | `mcp_server_kicad/_cst.py` | Standard-library s-expression concrete syntax tree, byte-preserving |
| Freerouting glue | `mcp_server_kicad/_freerouting.py` | 522 lines: jar download, Java check, pcbnew subprocesses |
| Plugin manifest | `.claude-plugin/plugin.json` | Claude Code plugin named `kicad` |
| Marketplace file | `.claude-plugin/marketplace.json` | Marketplace named `ProductOfAmerica` |
| Hooks | `hooks/hooks.json`, `hooks/session-start` | One SessionStart hook, one PreToolUse hook |
| Skills | `skills/*/SKILL.md` | using-kicad, circuit-design, schematic-plan, schematic-design, pcb-layout, verification |
| Reviewer agents | `agents/*.md` | bom-reviewer, code-reviewer, schematic-plan-reviewer |
| Desktop bundle | `mcpb/manifest.json` | Claude Desktop extension |

Installation (README.md:77-110): `claude plugin marketplace add ProductOfAmerica/mcp-server-kicad` then `claude plugin install kicad`, or `pip install mcp-server-kicad`.

What runs on the machine:

- The plugin starts the server with `uvx --from mcp-server-kicad mcp-server-kicad` (`.claude-plugin/plugin.json:12-19`). No version is pinned there, so each start resolves whatever release PyPI serves.
- The hooks run `bash` and `node` (`hooks/hooks.json:9,21`).
- Tools spawn `kicad-cli`, a Python interpreter that can import `pcbnew`, and `java -jar freerouting-2.5.0.jar` (`_shared.py:1124-1254`, `_freerouting.py:495-516`).

## 2. Routing

Freerouting version and source (`_freerouting.py:20-25`):

```python
_FREEROUTING_VERSION = "2.5.0"
_FREEROUTING_URL = (
    "https://github.com/freerouting/freerouting/releases/download/"
    f"v{_FREEROUTING_VERSION}/freerouting-{_FREEROUTING_VERSION}.jar"
)
_FREEROUTING_SHA256 = "f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7"
```

| Question | Answer | Evidence |
|---|---|---|
| Freerouting version | 2.5.0, pinned | `_freerouting.py:20` |
| How obtained | Downloaded at first use with `urllib.request.urlopen`, cached in `~/.local/share/mcp-server-kicad/freerouting-2.5.0.jar` | `_freerouting.py:145-212` |
| Integrity check | SHA-256 compared before saving and on every use | `_freerouting.py:161-167, 203-208` |
| Pin matches upstream | Yes: GitHub reports digest `sha256:f6f51bb0...b5de3c7` for the 64,599,107-byte asset | `gh api repos/freerouting/freerouting/releases/tags/v2.5.0` |
| User-supplied jar | `FREEROUTING_JAR` (absolute path), used with no hash check | `_freerouting.py:183-185` |
| Docker | Not used | `_freerouting.py` read in full |
| Java needed | 25 or newer | `_freerouting.py:40`, README.md:248 |
| Board export | `pcbnew.ExportSpecctraDSN` in a subprocess of KiCad's Python | `_freerouting.py:434-438` |
| IPC API | Not used: repository code search for `kipy` returns nothing | `gh api search/code` |
| Result import | `pcbnew.ImportSpecctraSES` then `pcbnew.SaveBoard` to `<stem>_routed.kicad_pcb` | `_freerouting.py:459-464`, `pcb.py:5549` |
| Original board modified | No. The routed board is a separate file | `pcb.py:5547-5584` |
| Existing tracks kept fixed | No option. Nothing is locked before export | `pcb.py:5468-5474` (signature), `pcb.py` grep for "locked" |
| Selected nets only | No option | `pcb.py:5468-5474` |
| DRC afterwards | Yes, `kicad-cli pcb drc --format json --severity-all`; only the two counts are returned; any failure is swallowed | `pcb.py:5595-5607` |

The tool's whole interface (`pcb.py:5468-5474`):

```python
def autoroute_pcb(
    pcb_path: str = PCB_PATH,
    max_passes: int = 20,
    num_threads: int = 1,
    timeout: int = 600,
    output_dir: str = OUTPUT_DIR,
) -> AutorouteResult:
```

The Freerouting command (`_freerouting.py:495-509`):

```python
    cmd = [
        java,
        "-jar",
        jar_path,
        "--gui.enabled=false",
        "--usage_and_diagnostic_data.disable_analytics=true",
        "-de",
        dsn_path,
        "-do",
        ses_path,
        "-mp",
        str(max_passes),
        "-mt",
        str(num_threads),
    ]
```

The export and import scripts (`_freerouting.py:434-438, 459-464`):

```python
    script = (
        wx_app_prelude() + "import pcbnew; "
        f"b = pcbnew.LoadBoard({pcb_path!r}); "
        f"pcbnew.ExportSpecctraDSN(b, {dsn_path!r})"
    )
```
```python
    script = (
        wx_app_prelude() + "import pcbnew; "
        f"b = pcbnew.LoadBoard({pcb_path!r}); "
        f"pcbnew.ImportSpecctraSES(b, {ses_path!r}); "
        f"pcbnew.SaveBoard({output_path!r}, b)"
    )
```

The DRC step (`pcb.py:5595-5607`):

```python
    try:
        drc_out = str(Path(out_dir) / f"{stem}_routed-drc.json")
        _run_cli(
            ["pcb", "drc", "--format", "json", "--severity-all", "--output", drc_out, routed_path],
            check=False,
        )
        ...
    except Exception:
        pass  # DRC is optional [source comment shortened here]
```

Sequence in `autoroute_pcb` (`pcb.py:5498-5618`): (1) resolve the jar, (2) check Java against the jar's class-file version, (3) count tracks and vias, (4) check that the pcbnew major matches the board format, (5) copy footprint keepout zones to board level in a temporary board, (6) export DSN, (7) run Freerouting, (8) import the SES onto the original board and save a routed copy, (9) reset footprint texts that sit more than 5 mm from their footprint origin, (10) run DRC.

### What KiCad itself does with existing tracks

This decides the "every existing track stays exactly where it is" requirement, and it applies equally if the group drives Freerouting directly.

KiCad source, `pcbnew/specctra_import_export/specctra_export.cpp:1619-1622`:

```cpp
                if( track->IsLocked() )
                    wire->m_wire_type = T_fix;    // tracks with fix property are not returned in .ses files
                else
                    wire->m_wire_type = T_route;  // could be T_protect
```

KiCad source, `pcbnew/specctra_import_export/specctra_import.cpp:377-404`:

```cpp
    // delete the old tracks and vias but save locked tracks/vias; they will be re-added later
    std::vector<PCB_TRACK*> locked;
    TRACKS tracks = aBoard->Tracks();
    aBoard->RemoveAll( { PCB_TRACE_T } );

    for( PCB_TRACK* track : tracks )
    {
        if( track->IsLocked() )
        {
            locked.push_back( track );
        }
        else
        {
            ...
            delete track;
        }
    }
    ...
    // Add locked tracks: because they are exported as Fix tracks, they are not
    // in .ses file.
    for( PCB_TRACK* track : locked )
        aBoard->Add( track );
```

Vias follow the same rule (`specctra_export.cpp:1673-1676`).

Consequences, as read from the source:

- A locked track is exported as `fix` and is kept as the same object on import.
- An unlocked track is exported as `route`, is deleted on import, and is replaced by whatever the session file holds for that net.
- `autoroute_pcb` never locks a track, and the plugin has no tool that locks tracks. On a board whose existing tracks are unlocked, every one of them goes through Freerouting and comes back as Freerouting wrote it.
- UNVERIFIED: whether Freerouting 2.5.0 returns unlocked pre-routed wires with unchanged geometry. Its optimizer is on in this tool (`-mt 1`; Freerouting's docs say "Set to `0` to disable route optimization", freerouting `docs/command_line_arguments.md:57-59` at v2.5.0).
- UNVERIFIED: whether Freerouting 2.5.0 leaves `fix` wires untouched in every case. I read KiCad's side only.

Freerouting 2.5.0 does have a net filter that the tool does not expose: "`-inc [net class names]` Lists net classes to ignore during autorouting" (freerouting `docs/command_line_arguments.md:73-76`).

## 3. The skill text

### pcb-layout (`skills/pcb-layout/SKILL.md`, 402 lines, read in full)

Method in brief:

1. Pre-flight: ERC at zero, annotation check, every footprint exists, board size and IPC class from a BOM file (lines 107-129).
2. Import the netlist, define the outline and rules, place footprints by functional group in a fixed priority order (connectors, ICs, decoupling capacitors, passives, bulk parts, test points) (lines 131-179).
3. Route power and sensitive nets by hand with `add_trace`, then route the rest or call `autoroute_pcb` (lines 139-140).
4. After autorouting: define net classes, widen power traces, add thermal vias, remove dangling stubs, add ground zones, fill, run DRC to zero (lines 235-282).
5. Export.

Assessment: generic. It is a competent beginner checklist for a new board laid out from nothing. It holds almost nothing about how to route.

Wrong, risky or vague:

| Line | Text | Problem |
|---|---|---|
| 10-15 | "NEVER use the Read, Write, or Edit tools on KiCad files" and "NEVER run kicad-cli commands via Bash" | Forbids the group's working method. The author's README names this instruction as a cause of the plugin's failures (README.md:43) |
| 24-25 | "If you find yourself thinking \"there's no MCP tool for this,\" you are wrong." | False by the author's own account: "It had no tool for some edits" (README.md:42) |
| 39-41 | "This is a mechanical execution phase" and do not ask the user | Unsuitable for a board that people depend on |
| 140 | "Route remaining traces ... (or use `autoroute_pcb`)" | No word on what happens to tracks already routed. Section 2 shows unlocked ones are replaced |
| 228 | "Signal vias: 0.3mm drill / 0.6mm annular ring" | Wrong term. 0.6 mm is the via diameter (`add_via` defaults `size=0.6, drill=0.3`, pcb.py:3186-3187). The annular ring is 0.15 mm |
| 238-239 | "The autorouter uses minimum-width traces for everything" | KiCad's DSN export reads net class track widths (`specctra_export.cpp:1173`). The skill defines net classes after autorouting (step 6a), which is the wrong order to get correct widths from the router. PARTLY VERIFIED: I saw the default net class width read at that line and did not read the per-class block |
| 230 | "one via ≈ 1A for 1oz copper" | Rule of thumb with no drill size or temperature rise stated |
| 185-195 | Trace width by current table | No source beyond "Use IPC-2152" for the last row. Values are plausible and conservative. UNVERIFIED against IPC-2152 |
| 265-266 | Dangling stubs "are cosmetic" | A stub is copper on a net and can cause clearance errors or act as an antenna. Not only cosmetic |
| 316-317 | Four layers "if the design has > 1 switching regulator" | Arbitrary threshold |
| whole file | No guidance on dense two-layer routing, on choosing which layer carries a crossing, on via placement to preserve a ground pour, or on completing a partly routed board | The job at hand is not covered |

Good, and worth keeping:

- DRC with zero violations is an exit gate, and the using-kicad skill refuses "probably" as evidence (`skills/using-kicad/SKILL.md:208`).
- The placement priority order and "decoupling caps < 3mm" from the power pin (lines 157-163).
- The post-autoroute review list in the verification skill: power trace width, missing zones, missing thermal vias, dangling tracks, excessive vias (`skills/verification/SKILL.md:334-344`).
- The tool docstring, not the skill, carries the best routing fact: one thread, "because freerouting prints \"Multi-threaded route optimization is broken and it is known to generate clearance violations\" on every run" (`pcb.py:5490-5493`).

### Other skills

- `using-kicad` and `verification` were skimmed, not read in full. Both open with the same prohibition on direct file access and on `kicad-cli`.
- There is no separate routing or placement skill. Placement and routing live only in pcb-layout.

## 4. KiCad version support

| Question | Answer | Evidence |
|---|---|---|
| Claims KiCad 10 | Yes: "KiCad 9.x or 10.x" | README.md:232 |
| Own file reads and writes on KiCad 10 | Claimed for schematics, boards, libraries | README.md:286-288 |
| Format 20260206 | The number appears in 14 files, among them tests and `docs/adr-cst-substrate.md`. `pcb.py` branches on `version > 20241229` and on `20251028`, not on 20260206 itself | `gh api search/code`, `pcb.py:492, 4248` |
| pcbnew 10 for routing | Required for a KiCad 10 board. A KiCad 10 board on pcbnew 9 is refused | `pcb.py:5529-5536` |
| CI on KiCad 10 | Linux matrix `kicad: ["9.0", "10.0"]` from the KiCad PPAs | `.github/workflows/kicad-suite.yml:99` |
| KiCad 10.0.8 specifically | UNVERIFIED. The CI installs whatever the 10.0 PPA holds that day; comments cite 10.0.5 and 10.0.7 | `kicad-suite.yml:96-98`, `_freerouting.py:251`, `pcb.py:5366` |
| Known pcbnew 10 problem | "Three of the nineteen boards KiCad 10 ships kill pcbnew's bindings on LoadBoard" (author's measurement) | `_shared.py:1227-1228` |

Interfaces it depends on:

| Interface | Used | For |
|---|---|---|
| Own s-expression parser (`_cst.py`) | Yes | Every read and write of its own |
| `kicad-cli` | Yes | ERC, DRC, exports, netlist for board update |
| `pcbnew` SWIG bindings (subprocess) | Yes | `fill_zones` (compute only) and `autoroute_pcb` (DSN export, SES import, SaveBoard) |
| KiCad IPC API | No | No `kipy` anywhere in the repository |

## 5. Safety

| Question | Finding | Evidence |
|---|---|---|
| Modifies project files in place | Yes, for most write tools. `add_trace`, `add_via`, `remove_footprint` and others rewrite the board through `_atomic_write` | `pcb.py:3137-3227` |
| `autoroute_pcb` in place | No. It writes `<stem>_routed.kicad_pcb` and `<stem>_routed-drc.json` beside the board | `pcb.py:5549, 5597` |
| Clearance check before `add_trace` | None. The segment is written as given | `pcb.py:3159-3176` |
| Network calls by the package | One: the jar download. `urlopen` appears only in `_freerouting.py` (and tests) | `_freerouting.py:201`, code search |
| Network calls by Freerouting | Its startup asks GitHub for the newest release; "it has no setting to turn that off" | README.md:259-260, `pcb.py:5452-5456` |
| Downloads an executable | Yes: a 65 MB jar, hash-pinned, then runs it with the user's Java | `_freerouting.py:193-212` |
| Shell commands from user content | No `shell=True`, `os.system`, `eval` or `exec` in `pcb.py`, `project.py`, `_shared.py`, `server.py`. Subprocesses take argument lists | grep of those files |
| Paths inside `python -c` scripts | Board paths are embedded with `!r` (Python repr) | `_freerouting.py:436-437` |
| Program lookup | Only absolute `PATH` entries are searched; relative overrides are ignored | `_shared.py:1004-1025` |
| Telemetry | None found in the package. Freerouting's analytics are switched off by flag | code search, `_freerouting.py:500` |
| Hooks in the plugin | Two. See below | `hooks/hooks.json` |
| Permissions | Runs as the user with full file access; no sandbox | plugin.json |
| Version pinning of the server | None. `uvx --from mcp-server-kicad` takes the current PyPI release at each start | `.claude-plugin/plugin.json:13-18` |
| License | GPL-3.0-or-later | NOTICE |

The PreToolUse hook (`hooks/hooks.json:15-26`), which matches `Read|Write|Edit`:

```
if(['.kicad_sch','.kicad_pcb','.kicad_sym','.kicad_mod','.kicad_pro','.kicad_prl'].some(e=>f.endsWith(e)))console.log(JSON.stringify({decision:'block',reason:'BLOCKED: Use kicad MCP tools (add_symbol, create_schematic, place_symbol, add_wire, etc.) instead of '+d.tool_name+' on '+f}))
```

The SessionStart hook (`hooks/session-start:7-15`) injects the whole using-kicad skill into every session inside an `<EXTREMELY_IMPORTANT>` wrapper. The server's own instructions repeat the rule (`server.py:14-20`):

```
"- NEVER read, edit, or write KiCad files (.kicad_sch, .kicad_pcb,"
" .kicad_sym, .kicad_mod, .kicad_pro) directly. All manipulation"
" MUST go through these MCP tools.\n"
"- NEVER run kicad-cli commands directly. Use the export, ERC, and"
" DRC tools provided by this server.\n"
```

For this group the hook is the main hazard. With the plugin enabled, Claude Code would be blocked from the Read, Write and Edit calls on `.kicad_pcb` and `.kicad_sch` files that the kicad-text workflow is built on, and would be told not to call `kicad-cli`. UNVERIFIED: whether the current Claude Code release honors a `{decision:'block'}` object printed by a PreToolUse hook. I did not run it.

Nothing malicious was found in what I read. The author's handling of the download (pin, hash before save, hash on every use, analytics off, honest `openWorldHint`) is more careful than usual.

## 6. Health

| Measure | Value | Evidence |
|---|---|---|
| Repository created | 2026-03-09 | `gh api repos/...` |
| First PyPI release | 0.4.2 on 2026-03-11 | PyPI JSON API |
| Latest PyPI release | 0.21.1 on 2026-10-20 | PyPI JSON API |
| Releases on PyPI | 68 | PyPI JSON API |
| Releases in 2026-03 | 42 | PyPI JSON API |
| Releases in 2026-08 | 24 | PyPI JSON API |
| Releases in 2026-10 | 2 | PyPI JSON API |
| Commits on `main` in 2026-03 | 290 | `gh api .../commits --paginate` |
| Commits on `main` in 2026-08 | 325 | same |
| Commits on `main` in 2026-09 | 1 | same |
| Commits on `main` in 2026-10 | 268 | same |
| Commits on `main` in 2026-11 | 0 | same |
| Commits in the last six months (since 2026-05-25) | 594 | same |
| Last commit on `main` | 2026-10-23, a Dependabot merge | same |
| Last push to any branch | 2026-11-19, Dependabot branches | `pushed_at`, branch list |
| Contributor accounts | 5 | `gh api .../contributors` |
| Commits by ProductOfAmerica | 803 | same |
| Commits by github-actions[bot] | 74 | same |
| Commits by peterpolidoro | 4 | same |
| Commits by dependabot[bot] | 2 | same |
| Commits by claude | 1 | same |
| Open issues | 0 | `gh api search/issues` |
| Closed issues | 58 | same |
| Pull requests | 102 | same |
| Stars | 16 | `gh api repos/...` |
| Forks | 8 | same |
| Declared status | "Maintenance mode: security and KiCad compatibility fixes only" | repository description, README.md:32 |

Issues and pull requests that mention board autorouting:

| Number | Kind | Date | Title |
|---|---|---|---|
| 36 | PR | 2026-08-14 | fix: derive the Java requirement from the jar, and stop routing multi-threaded |
| 41 | PR | 2026-08-14 | fix: stop a unit test downloading the freerouting jar from GitHub |
| 28 | PR | 2026-08-12 | fix: check the path before spawning kicad-cli, pcbnew, or the router |
| 151 | PR | 2026-10-19 | Pin and hash-check the Freerouting download, run it headless with analytics off |
| 118 | issue | 2026-10-10 | Board writers and reads: dangling tracks, zone fills, coordinates, outlines, arcs, back-side text |

Most other "routing" hits (issues 75, 102-106, PR 68, PR 121) concern schematic wire routing, which is what `docs/adr-routing-safety.md` and `tools/routing_harness/` are about. No issue asks for fixed tracks or partial routing. I did not open the issue bodies.

Tests and CI:

- Tests exist and are large: 115 Python files, with property-based generators (Hypothesis) and KiCad itself used as the judge (`pyproject.toml:56-61`, `.github/workflows/nightly.yml`).
- CI runs ruff, pyright and pytest on Python 3.11 to 3.14 (`.github/workflows/ci.yml`), and a KiCad suite on KiCad 9.0 and 10.0 (`kicad-suite.yml:99`). The most recent CI and KiCad-suite runs on 2026-11-19 passed. The nightly "Test ladder" run on 2026-11-16 failed (`gh api .../actions/runs`).
- Autorouting is tested through mocks only. `tests/test_freerouting.py` covers the jar pin, the hash check, the Java check, interpreter discovery and keepout promotion. Every `autoroute_pcb` test in `tests/test_pcb_write_tools.py` patches the DSN export, the router and the SES import (for example `_ensure_jar=lambda: ("/fake/freerouting.jar", None)` at line 311). The workflows I grepped install no Java. I found no test that runs Freerouting on a real board. UNVERIFIED for workflows not read (`release.yml`, `windows.yml`, `macos-discovery.yml`).

The author's own measurement (README.md:36-46), which I cannot reproduce because "the test material is not published":

- "Six single edits on a public KiCad 10 design ... three runs each. Plain Claude Code got all 18 right. With the plugin, 3 of 18 were right."
- "A long session of 20 board edits. Both got every edit right, and the plugin's sessions used about 1.8 times as much context."
- "What to use instead: a coding agent such as Claude Code, with KiCad installed. Ask it to check its changes with `kicad-cli` (netlist export, ERC, DRC) before it finishes."

## 7. Verdict for our use (opinion, separate from the facts above)

What it would give beyond calling Freerouting ourselves:

- A tested download with a pinned hash, and a Java version check read from the jar.
- A headless pcbnew recipe that has had its failure modes worked out (wxApp prelude, `PYTHONHOME` stripping, crash messages).
- Footprint keepout promotion before DSN export, and a footprint text repair after import.
- A routed copy plus a DRC JSON in one call.

All of these are a few dozen lines that can be reproduced in a script the group owns.

What it would cost or risk:

- It cannot do the job as specified. There is no fixed-track control and no net selection, and it locks nothing, so unlocked existing tracks are replaced on import.
- The plugin's hook blocks Read, Write and Edit on KiCad files and its instructions forbid `kicad-cli`. That removes the group's current method for the whole session.
- 109 tool definitions and an injected skill in every session. The author measured about 1.8 times the context use.
- Java 25 and a 65 MB jar, which driving Freerouting directly also needs.
- An unpinned `uvx` launch of a single-maintainer package in maintenance mode.

Recommendation: do not install. Drive Freerouting directly with a small script modeled on `_freerouting.py` and `autoroute_pcb`, with three changes: (1) lock every existing track and via in a working copy before DSN export, so that KiCad exports them as `fix` and keeps them on import, (2) pass `-mt 0` or test that the optimizer leaves `fix` wires alone, (3) compare the track set before and after as an identity check, then run `kicad-cli` DRC. Whether Freerouting can complete 25 connections on a dense two-layer board around fixed copper is a separate question that this evaluation does not answer.

Ratings:

| Aspect | Rating | Basis |
|---|---|---|
| (a) Quality of code | High | The code I read is defensive, documents each decision with a dated measurement, uses argument-list subprocesses and atomic writes, and has a very large test suite judged by KiCad itself |
| (b) Quality of the skill guidance | Low | The pcb-layout skill is a generic new-board checklist with a wrong via term, a backwards net-class order, no partial-routing guidance, and a prohibition that the author measured as harmful |
| (c) Safety | Medium | The package itself is careful (pinned and hashed download, no telemetry, original board untouched by autoroute), but the plugin's hook blocks direct KiCad file access, `add_trace` writes in place with no checks, and the server version is unpinned |
| (d) Maintenance health | Low | One maintainer, declared maintenance mode since October 2026, no commits on `main` since 2026-10-23, and development arrived in three bursts (March, August, October) |

## What we can learn from it

1. KiCad keeps a track through the Specctra round trip only if it is locked (KiCad source, quoted in section 2). Lock first.
2. `pcbnew.ExportSpecctraDSN` "does not export keepout zones defined inside a footprint" (author's claim, `pcb.py:5358-5359`). Copy them to board level in a temporary board. I confirmed that the export handles board-level rule areas (`specctra_export.cpp:853-930, 1311-1315`) and did not confirm the footprint-level omission.
3. A headless pcbnew script needs a wxApp before it touches a board, or it can hang or die (author's claim, `_freerouting.py:261-284`).
4. Strip `PYTHONHOME` when launching KiCad's Python from a `uv` environment (`_freerouting.py:297-302`).
5. Freerouting 2.5.0 needs Java 25: its classes are "class file major 69" (author's claim, `_freerouting.py:37-40`).
6. Run Freerouting with `--gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true -de in.dsn -do out.ses -mp N -mt 1`. Multi-threaded optimization "is known to generate clearance violations" (`pcb.py:5491-5492`). `-mt 0` disables optimization and `-inc` skips named net classes (Freerouting docs).
7. Pin the jar by URL and SHA-256. The value f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7 matches GitHub's digest for `freerouting-2.5.0.jar`.
8. After SES import, footprint texts "can come back scrambled far from their footprint" (author's claim, `pcb.py:5418-5419`). Check for that in the diff.
9. `SaveBoard` writes in the running pcbnew's format (`pcb.py:5538-5539`). Route into a copy, never onto the original.
10. Define net classes before export, since the DSN carries net class widths (see the caveat in section 3).

## UNVERIFIED

- Whether `autoroute_pcb` works end to end on a KiCad 10.0.8 board in format 20260206. No test runs the real router.
- Whether Freerouting 2.5.0 changes the geometry of unlocked pre-routed wires, and whether it always leaves `fix` wires untouched.
- KiCad 10.0.8 source. I read 10.0.7. A 10.0.8 tag exists.
- The claim that footprint-level keepouts are missing from KiCad's DSN export.
- The per-net-class width block of KiCad's DSN export.
- The author's A/B figures (3 of 18, 18 of 18, 1.8 times context).
- Whether Claude Code honors the PreToolUse hook's `{decision:'block'}` output as written.
- The trace-width table against IPC-2152.
- Whether `release.yml`, `windows.yml` or `macos-discovery.yml` run Freerouting for real.
- PyPI download counts and any third-party reviews. No web search was made.

## Not checked

- Files not read: `schematic.py`, `symbol.py`, `footprint.py`, `_connectivity.py`, `_netlist_import.py`, `models.py`, the body of `_cst.py`, most of `pcb.py` and `project.py` (grepped only), `agents/*.md`, the circuit-design, schematic-plan and schematic-design skills, `docs/adr-cst-substrate.md`, `tools/routing_harness/`, most tests, issue bodies.
- The using-kicad and verification skills were skimmed, not read in full.
- The published wheel on PyPI was not unpacked or compared with the repository. The findings describe the repository at f972bfb, whose `pyproject.toml` says 0.21.1.
- Nothing was run, so no behavior is confirmed by execution.
