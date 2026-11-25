STATUS: COMPLETE

# kicad-mcp-pro: read-only evaluation (2026-11-25)

Subject: https://github.com/oaslananka/kicad-mcp-pro and https://pypi.org/project/kicad-mcp-pro/

Method: reading only. Nothing from the project was installed or executed. Source was read through `gh api` at commit `8a50c938a4011b45036ba249afef492c9e18a243` (branch `main`, committer date 2026-11-24T21:56:25Z), which corresponds to release 4.22.6. Paths and line numbers below refer to that commit. The companion file `2026-11-25-kicad-mcp-pro-sources-log.md` lists every call. Statements marked UNVERIFIED were not confirmed. Statements marked INFERENCE follow from reading code that was not run.

## Outcome in brief

kicad-mcp-pro is a large, very young, single-maintainer MCP server (396 tools) whose Freerouting path does not fit the job at hand. On this machine (KiCad 10.0.8, Linux) its Specctra export step cannot run headlessly, because it relies on a `kicad-cli pcb export specctra` command that KiCad 10.0.8 does not have. It has no option to keep existing tracks fixed and no option to route only selected nets (only an exclusion list). Its session import is its own text writer that appends tracks to the board file in place, with no backup, and then lets `kicad-cli pcb upgrade --force` rewrite the file. DRC is not run after the autoroute. The `pcb-design` skill is a tool index with a generic checklist and contains no routing method. The part worth learning from is a separate piece of code: a DRC preflight that compares a baseline and a candidate board on disposable copies.

## 1. What it is

| Item | Value | Evidence |
|---|---|---|
| Description | MCP server for KiCad | `gh api repos/oaslananka/kicad-mcp-pro`, field `description` |
| License | AGPL-3.0-only | PyPI JSON `info.license`; GitHub `license.spdx_id` = AGPL-3.0 |
| Main language | Python | `gh api .../languages`: Python 13,816,008 bytes |
| Second language | TypeScript | same call: TypeScript 1,753,112 bytes |
| Files in repository | 2887 | `git/trees/main?recursive=1`, not truncated |
| Python files under `src/` | 511 | tree listing |
| Bytes of Python under `src/` | 5,238,523 | tree listing |
| Python files under `tests/` | 993 | tree listing |
| Bytes of Python under `tests/` | 7,424,412 | tree listing |
| MCP tools in the full catalog | 396 | `docs/evidence/progressive-disclosure-profile-snapshot.json`, profile `expert`, `declaredTools` |
| Tools in the default profile | 25 | same file, profile `default`, mode `readonly` |
| Estimated context cost of the full catalog | 59,968 tokens | same file, profile `expert`, `estimatedCatalogTokens` (the project's own estimate) |
| Required Python | 3.13 or newer | PyPI JSON `requires_python` = `>=3.13` |
| Python on this machine | 3.12.3 | `python3 --version` |
| Core runtime dependencies | 24 | PyPI JSON `requires_dist`, entries without an `extra` marker |
| Wheel size | 1,583,533 bytes | PyPI JSON, `kicad_mcp_pro-4.22.6-py3-none-any.whl` |

Components:

- One MCP server, the Python package `kicad_mcp`, entry point `kicad-mcp-pro = "kicad_mcp.server:main"` (`pyproject.toml`, `[project.scripts]`). A second entry point, `kicad-mcp-cloud-connector`, serves an optional hosted relay.
- A Claude Code plugin manifest, `.claude-plugin/plugin.json`. It names `"mcpServers": "./.mcp.json"` and seven skills: `kicad-design-review`, `pcb-design`, `drc-check`, `fabrication-output`, `schematic-review`, `visual-excellence`, `wired-subcircuit-design`. It has no `hooks` key.
- `.mcp.json` starts the server with `uvx kicad-mcp-pro --transport stdio` and sets `KICAD_MCP_OPERATING_MODE` to `readonly` and `KICAD_MCP_PROFILE` to `default`. This entry does not pin a version. The second manifest, `mcp.json`, pins `kicad-mcp-pro==4.22.6`.
- A KiCad action plugin under `packages/kicad-plugin/` (the "Companion"). It is the only place that imports `pcbnew` (`packages/kicad-plugin/kicad_mcp_companion.py:17`).
- An npm wrapper, a cloud application under `apps/`, and integrations for other agent hosts. These were not examined in depth.
- The same seven skills are copied to five places (`skills/`, `.agents/skills/`, `.opencode/skills/`, `src/kicad_mcp/data/agent_skills/`, `integrations/gemini-cli/...`). `diff -q` showed the `pcb-design` copies are identical.

Notable dependencies (PyPI JSON `requires_dist`): `mcp[cli]>=2.2.0,<3.0.0`, `kicad-python>=0.6,<0.9` (the IPC API client), `kicad-sch-api`, `sexpdata`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp`, `authlib`, `cryptography`, `pyjwt`, `starlette`, `websockets`, `pillow`, `resvg-py`. The `freerouting` extra is empty (`pyproject.toml:99`, `freerouting = []`), so it installs nothing.

What it runs on the user's machine: the Python server over stdio; `kicad-cli` as a subprocess; in the routing path, `docker run` or `java -jar`. 27 files under `src/` call `subprocess`. No `shell=True`, `os.system` or `os.popen` appears in `src/` or `packages/` (grep, no hits).

Prerequisites present on this machine: `java` is at `/usr/bin/java`. `docker`, `uv` and `uvx` are not on the path (`which`).

## 2. Routing

### 2.1 Freerouting version and how it is obtained

Not bundled and not downloaded by the Python code. Two modes:

- Docker (the default, `use_docker: bool = True`). The image is a configuration value: `freerouting_image: str = Field(default="ghcr.io/freerouting/freerouting:2.1.0")` (`src/kicad_mcp/config.py:64`). Docker pulls it from the GitHub container registry at first use. The image is referenced by tag, not by digest.
- A user-supplied JAR: `freerouting_jar: Path | None = Field(default=None)` (`config.py:63`), set with `KICAD_MCP_FREEROUTING_JAR` or the tool argument `freerouting_jar_path`. Run as `java -jar <jar> -de <dsn> -do <ses> -mp <n> -mt <n> --router.max_passes=<n> ...` (`src/kicad_mcp/utils/freerouting.py:380-394`).

The repository is not consistent about the version: `docker-compose.yml:21` names `ghcr.io/freerouting/freerouting:2.5.0@sha256:6c19...`, while the code default is 2.1.0. A grep of `src/` for Freerouting download URLs found none.

Every run passes these flags (`freerouting.py:25-31`):

```python
FREEROUTING_PRIVACY_ARGS: tuple[str, ...] = (
    "--usage_and_diagnostic_data.disable_analytics=true",
    "--profile.allow_telemetry=false",
    "--gui.enabled=false",
    "--api_server.enabled=false",
    "--mcp_server.enabled=false",
)
```

These were added after issue #1785 (opened 2026-11-17, closed 2026-11-19), which reported that Freerouting 2.x was being run with analytics, telemetry and its servers at their defaults. This is a fact to carry into any direct use of Freerouting 2.x. Whether Freerouting honors each flag is UNVERIFIED here.

### 2.2 Board export

Only through `kicad-cli`, or a file a person exported from the GUI. Not through `pcbnew` and not through the IPC API. `freerouting.py:268-272`:

```python
variants = [
    [cli, "pcb", "export", "specctra", "--output", str(target), str(pcb_path)],
    [cli, "pcb", "export", "specctra", "--input", str(pcb_path), "--output", str(target)],
]
```

The call is gated by a probe of the CLI help text (`src/kicad_mcp/discovery.py:254`, `supports_specctra_export=has("specctra", " dsn ")`). If that fails, the code looks for an existing `.dsn` beside the board or under `routing/` or `output/routing/` (`freerouting.py:303-313`), and otherwise raises (`freerouting.py:315-319`):

```python
raise ManualStepRequiredError(
    "Headless Specctra DSN export is not available from this KiCad CLI "
    f"({cfg.kicad_cli}). In KiCad's PCB Editor run File > Export > Specctra DSN and "
    f"save it to {target} (or next to {pcb_path.name}), then retry."
)
```

Verified on this machine: `kicad-cli version` prints `10.0.8`, and `kicad-cli pcb export --help` lists `3dpdf, brep, drill, dxf, gencad, gerbers, glb, hpgl, ipc2581, ipcd356, odb, pdf, ply, pos, ps, stats, step, stl, stpz, svg, u3d, vrml, xao`. There is no `specctra`. The tool's headless DSN export therefore cannot work here. A person (or our own `pcbnew` script) would have to produce the DSN first.

One more trap: `export_dsn` returns an existing target file without regenerating it (`freerouting.py:296-297`, `if target.exists(): return target`). A stale DSN from an earlier board state would be routed silently.

### 2.3 Keeping existing tracks fixed

The tool has no parameter or code for this. A grep of `freerouting.py`, `router_core.py` and `routing/autorouter.py` for `protect`, `fixed`, `existing track` and `keep existing` returned nothing. Whatever happens to existing tracks is decided by KiCad's DSN exporter and by Freerouting. UNVERIFIED (from memory, not checked in this session): KiCad's Specctra exporter writes existing tracks into the DSN `(wiring ...)` section with type `protect`.

### 2.4 Routing only selected nets

There is no include list. There are two exclusion arguments on `route_autoroute_freerouting` (`src/kicad_mcp/tools/routing_autorouter.py:54-64`):

- `net_classes_to_ignore`, passed to Freerouting as `-inc` (`freerouting.py:358-359`).
- `exclude_nets`. The runner writes a copy `<stem>.excluded.dsn` with those nets' `(net ...)` blocks and class memberships deleted from the `(network ...)` section (`freerouting.py:161-190` and `549-565`). The docstring says: "Their pads stay in the placement as obstacles without a net, so Freerouting leaves them unrouted."

To route about 25 nets on our board we would have to list every other net in `exclude_nets`. INFERENCE: the filter edits only the `(network ...)` section, so existing wires of an excluded net remain in `(wiring ...)` and would reference a net that no longer exists in the file. How Freerouting treats that is UNVERIFIED. This code is one week old (issue #1785; before the fix, `exclude_nets` was passed as `-inc` and "the net is routed" anyway).

### 2.5 Import of results

Not through KiCad. The tool has its own text writer, `apply_ses_to_pcb` in `src/kicad_mcp/utils/router_core.py:252-294`. It parses the SES with regular expressions, converts units, flips Y, and appends one-line items before the final parenthesis of the board file (`router_core.py:232-236`):

```python
lines.append(
    f"{indent}(segment (start {_fmt(seg.start[0])} {_fmt(seg.start[1])}) "
    f"(end {_fmt(seg.end[0])} {_fmt(seg.end[1])}) (width {_fmt(seg.width_mm)}) "
    f'(layer "{seg.layer}") {net} (uuid "{uid}"))'
)
```

Points that matter for our case:

- It never removes, compares or deduplicates existing tracks, other than items carrying its own deterministic UUIDs (`router_core.py:272-282`). INFERENCE: if the SES repeats the pre-existing wires of a net, they are appended a second time on top of the originals. Whether a Freerouting SES repeats protected wires is UNVERIFIED.
- Vias are always written as through vias on `"F.Cu" "B.Cu"` (`router_core.py:53`), with a default of 0.6 mm and 0.3 mm drill when the padstack name does not encode a size (`router_core.py:30-31`). That is adequate for a two-layer board. The default is a silently chosen value.
- KiCad 10 named-only nets (`(net "NAME")`) are handled (`router_core.py:261-267`). This was added after issue #1784 (opened 2026-11-17, closed 2026-11-19), which reported that `route_apply_ses` "refuses every board saved by KiCad 10". The whole Freerouting round trip on a KiCad 10 board has therefore worked for about one week at most.
- The write is in place. `_transactional_board_write` (`src/kicad_mcp/tools/pcb.py:1285-1312`) writes a temporary file in the board's directory and replaces the board (`temp_path.replace(board_file)`). It makes no backup copy. It then calls `upgrade_generated_file(board_file, "pcb", ...)`, which runs `kicad-cli pcb upgrade --force` on a temporary copy and writes the result over the board (`src/kicad_mcp/file_formats.py:64-97`). KiCad thus re-serializes the whole file after every write. INFERENCE: after that rewrite the appended items are in KiCad's multi-line form, so the single-line UUID filter that makes re-application idempotent would no longer match, and a second application would duplicate the routing. The unit test for idempotency (`tests/unit/test_router_core.py:80-86`) does not pass through the upgrade step.

The tool's own documentation contradicts its code here. The docstring of `route_autoroute_freerouting` says "Applying the routed SES session back to the board has no headless path in KiCad, so this returns a human-gated result" (`routing_autorouter.py:65-72`), while `routing/autorouter.py:301-304` applies the SES headlessly. `FreeRoutingRunner.import_ses` (`freerouting.py:577-591`) and the tool `route_import_ses` still only stage the file and ask for the GUI import.

### 2.6 DRC afterwards

Not run by the autoroute tool. The success text says (`routing/autorouter.py:192-193`): "Next step: run run_drc() to verify the routed board, then pcb_fill_all_zones() to fill copper pours." Freerouting's own DRC report is requested with `-drc output/routing/freerouting.drc.json` (`freerouting.py:397-398`), which is not KiCad DRC. The routed percentage in the result is parsed from Freerouting's console text, and falls back to `100.0 if ses_ok else 0.0` when no percentage is found (`freerouting.py:239`); a non-empty SES is then reported as 100 % routed.

### 2.7 A second, separate routing path

The package also has a single-connection planner that is independent of Freerouting: `src/kicad_mcp/routing/path_planner.py` (a grid A* search restricted to horizontal, vertical and 45-degree moves, by its own header "NOT a substitute for full KiCad DRC or native interactive shove routing") with tools `route_plan_between_pads` and `route_apply_candidate` (`src/kicad_mcp/tools/routing_manual_tracks.py:709-755`). These are decorated `@requires_kicad_running`, so they need the KiCad GUI open with the IPC API enabled. They work on one copper layer per candidate; a one-via variant exists (`tools/routing_one_via.py`). The maintainer's own open issue #1394 (opened 2026-10-21) states that "The agent's manual coordinate choices presently supply most of the routing intelligence" and lists constraint-aware planning as unfinished.

## 3. The skill text

`skills/pcb-design/SKILL.md` was read in full (153 lines, 5860 bytes). No separate routing or placement skill exists. `skills/drc-check/SKILL.md` was also read in full.

Method of `pcb-design`, summarized:

1. Set and inspect the project (`kicad_set_project`, `kicad_get_project_info`), load design intent.
2. Read the board with the `pcb_get_*` tools (stackup, rules, footprints, nets, tracks, vias, zones).
3. For placement, call scoring tools before proposing edits. For routing, "inspect ratsnest, tracks, vias, net classes, stackup, and constraints before proposing route changes" (line 112).
4. Write only with permission, and only through MCP tools.
5. Re-run `run_drc` and the quality gates "after every meaningful edit" (line 114).
6. Report verified output, assumptions, changes and remaining risks separately. Never call the board ready for fabrication.

Assessment:

- It is generic. It is a catalog of 48 tool names with a ten-step checklist. It gives no routing guidance at all: no layer strategy, no via rules, no ordering of nets, no width or clearance reasoning, no advice on dense two-layer boards. The words `Freerouting`, `autoroute`, `DSN` and `SES` do not appear. `route_` appears once, inside the name `pcb_route_corner_style_gate`.
- The tool names are real. Every backticked tool name in the skill has a row in `docs/tools-reference.generated.md` (checked by script; the only non-matches were the words `cd`, `sed` and `blocked`).
- It does not say that the routing and write tools are absent from the default profile. The plugin starts the server in `readonly` mode with 25 tools, so most of the "PCB modification tools" the skill lists are not callable until the user changes profile and mode. The skill says to stop and report in that case (line 88), which is correct behavior but means the plugin as shipped cannot route.
- One rule conflicts directly with our practice. Line 87: "Do **not** rewrite `.kicad_pcb` or `.kicad_sch` with `sed`, regex-based Python, or other ad-hoc text mutation as a fallback when a required MCP tool is unavailable." Our boards are edited as text and through `pcbnew`. Loading this skill would instruct the agent against the established workflow. (The tool's own SES importer is a regex-based text mutation of the `.kicad_pcb`.)
- Nothing in it is technically wrong. It is vague where it matters.

Worth keeping from the skill texts:

- The report shape: verified tool output, assumptions, changes made, and remaining risks as separate sections (`pcb-design` line 115).
- "Read-only observations before any mutation" as a required part of every response (line 123).
- Stop when "DRC or quality-gate output is missing after a layout-changing operation" (line 137).
- The waiver record in `drc-check`: rule or violation ID, location, expected requirement, actual deviation, engineering rationale, human approval; and "Do not add DRC exclusions automatically just to make a gate pass."

Worth keeping from the code rather than the skill (`src/kicad_mcp/pcb/route_drc_preflight.py:190-250`, `src/kicad_mcp/validation/drc_report.py:220-260`):

- Run `kicad-cli` DRC on two disposable copies, a baseline and a candidate, and compare. The user's board is not touched until the candidate passes.
- Compare violations by identity, not by count: "Report counts alone cannot establish non-regression: use finding identity."
- Check connectivity per net: every net that was routed must have fewer unconnected items, and no other net may change. The stated reason: "KiCad can silently reconcile a mislabelled copper segment's net to the pad it touches without reporting a short."
- Prove that the custom rules file was actually loaded, by appending a deliberately failing sentinel rule to the disposable copy and requiring its violation to appear: "KiCad may ignore a malformed .kicad_dru and return success."
- Hash the project and rules files before and after, and reject the evidence if they changed during the check.

## 4. KiCad version support

| Question | Finding | Evidence |
|---|---|---|
| Claims KiCad 10 | Yes, as the primary target | `compatibility.yaml`: `primary: 10.0.x`, `latestVerified: 10.0.7` |
| KiCad 10.0.8 named as verified | No | same file; 10.0.8 appears only in a user's issue (#1784) |
| KiCad 9 | Dropped | `compatibility.yaml`, `dropped: range: 9.x` |
| Board fixtures at format 20260206 | 2 | grep of `(version ...)` over all `.kicad_pcb` in the repository: 13 at 20240101, 1 at 20240108, 13 at 20250216, 1 at 20250316, 2 at 20260206 |
| Uses `pcbnew` SWIG bindings | No, forbidden by policy | `docs/adr/0007-...md`: "There is no SWIG fallback. Production imports or calls to `pcbnew` remain forbidden" |
| Uses `kicad-cli` | Yes | DRC, exports, `pcb upgrade` (`file_formats.py`, `route_drc_preflight.py`) |
| Uses the IPC API | Yes, for live edits, through `kicad-python` | `requires_dist`; `@requires_kicad_running` on the manual routing tools |
| Parses files itself | Yes | `sexpdata`, its own `sexpr` module, regex writers such as `router_core.py` |

The IPC API in KiCad 10 needs the GUI running with a board open (ADR-0007, selection order item 2). The project's plan for headless IPC depends on KiCad 11's `kicad-cli api-server` (`compatibility.yaml`, `preview`).

## 5. Safety

| Question | Finding | Evidence |
|---|---|---|
| Modifies project files in place | Yes, in write modes | `tools/pcb.py:1285-1312`; no backup; followed by `kicad-cli pcb upgrade --force` |
| Default mode | Read-only | `config.py:147-148`, `operating_mode ... default="readonly"`; `.mcp.json` |
| Writes extra files into the project | Yes | `output/routing/board.dsn`, `board.ses`, `freerouting.drc.json`, `<stem>.excluded.dsn` |
| Network calls in the local stdio server by default | None found | `docs/privacy.md`: "does not phone home"; URL grep of `src/` shows outbound hosts only in optional features |
| Optional outbound hosts | Present in the package | `kicad-mcp-pro.oaslananka.dev` (cloud relay), Nexar, Digi-Key, Mouser, `jlcsearch.tscircuit.com`, OpenAI, NVIDIA, opencode.ai (URL grep of `src/**/*.py`) |
| Telemetry | Off by default | `config.py:113`, `telemetry_enabled: bool = Field(default=False)`; turned on if `OTEL_EXPORTER_OTLP_ENDPOINT` is set (`config.py:233-234`) |
| Downloads executables | Indirectly | `uvx` downloads the package and its dependencies, and a Python 3.13 if absent (UNVERIFIED for this machine); Docker pulls the Freerouting image by tag |
| Shell commands built from user or file content | No shell | Commands are argument lists passed to `subprocess.run`; no `shell=True` in `src/` or `packages/` |
| Path confinement | Present | `cfg.resolve_within_project(...)` on DSN, SES and report paths (`freerouting.py:293`, `routing/autorouter.py:267-269`). Exception: `freerouting_jar_path` is taken from the tool argument and passed to `java -jar` after `expanduser()` (`routing/autorouter.py:83-85`), so a tool call can name any JAR on disk |
| Hooks installed into Claude Code | None | `.claude-plugin/plugin.json` has no `hooks` key; `lefthook.yml` and `scripts/install_git_hooks.py` are for the project's own development |
| Docker mount | The common parent of the DSN and SES paths, read-write, at `/work` | `freerouting.py:331-346` |
| Version pinning | Not pinned in the plugin's `.mcp.json` | `uvx kicad-mcp-pro` with no version; with about four releases a week, each start may run new code |
| License | AGPL-3.0-only | PyPI JSON; `LICENSE` |

The cloud relay is opt-in (`README.md:129`, "Cloud is opt-in; local KiCad tools do not require a Cloud account"). It was not audited.

AGPL-3.0 does not restrict running the tool on our boards. It would matter only if we copied its code into our own scripts.

## 6. Health

| Measure | Value | Evidence |
|---|---|---|
| Repository created | 2026-05-31 | `gh api repos/...`, `created_at`; first commit `4b5653b8`, 2026-05-31T23:45:08Z |
| First release now on PyPI | 3.13.0, 2026-06-21 | PyPI JSON and simple index |
| Latest release | 4.22.6, 2026-11-24 | PyPI JSON |
| Releases on PyPI | 92 | PyPI JSON |
| Span of those releases | 156 days | computed from PyPI upload times |
| Releases per week | 4.13 | computed, 92 over 156 days |
| Releases in November 2026 to date | 37 | computed from PyPI upload times |
| Releases on 2026-11-24 | 6 | computed from PyPI upload times |
| Total commits on `main` | 1750 | `commits?per_page=1`, last page number |
| Commits in the last six months | 1750 | same; the repository is younger than six months |
| Human contributors | 9 | `contributors` endpoint, accounts of type User |
| Commits by the maintainer account | 1321 | same endpoint, `oaslananka` |
| Commits by the maintainer's bot | 246 | same endpoint, `oaslananka-ops[bot]` |
| Largest outside contributor | 17 commits | same endpoint, `peterus` |
| Stars | 235 | `stargazers_count` |
| Forks | 42 | `forks_count` |
| Open issues | 12 | search API, `is:issue is:open` |
| Closed issues | 356 | search API, `is:issue is:closed` |
| Open pull requests | 1 | search API |
| Closed pull requests | 1533 | search API |
| Issues opened by the maintainer or his bot | 310 of the first 368 listed | search API, author tally (266 + 44) |
| Issues matching "routing" | 51 | search API |
| Issues matching "freerouting" | 7 | search API |
| Issues matching "autoroute" | 5 | search API |
| Coverage floor | 83 % | `pyproject.toml:184`, `fail_under = 83` |
| Workflows | 47 | `.github/workflows/` listing |
| Latest CI on `main` | success | `actions/runs?branch=main`, runs of 2026-11-24T21:56 |

Version history before 3.13.0: `CHANGELOG.md` lists releases back to `[1.0.0] - 2026-05-20`, which is earlier than the GitHub repository's creation date. A web search returned PyPI pages for versions 1.0.5 through 3.1.5; requests for `https://pypi.org/pypi/kicad-mcp-pro/<version>/json` for 1.0.5, 2.3.0, 3.0.1 and 3.12.0 returned 404 today. The reason those releases are gone is UNVERIFIED.

Tests exist and are extensive in volume. For routing: `tests/unit/test_freerouting.py`, `test_freerouting_exclude_nets.py`, `test_freerouting_privacy_flags.py`, `test_router_core.py`, `test_routing_autorouter_service.py`, `tests/integration/test_routing_tools.py`. They test command construction, DSN filtering, SES parsing and the text writer against small inline fixtures. Freerouting itself is never run: the integration test replaces `subprocess.run` with a fake (`tests/integration/test_routing_tools.py:71`), and no workflow file mentions Freerouting (grep of `.github/workflows`, no hits). No test covers a board that already has tracks.

The three routing defects that an outside user reported on 2026-11-17 (#1784, #1785, #1771) had been in the code since at least version 4.6.1 and were not caught by this test suite. They were closed within two days.

No independent third-party review was found by web search. Results were the project's own pages, package listings, and one post by the author.

## 7. Verdict for our use

This section is judgment. The facts are above.

What it would give beyond calling Freerouting ourselves:

- A command line for Freerouting 2.x with the telemetry and server flags switched off. This is five strings and can be copied as knowledge.
- A net-exclusion filter for DSN files. Useful as an idea; a week old and untested against a live router.
- A headless SES importer that avoids KiCad's GUI import. This is the piece closest to our need, and also the riskiest: it appends without regard to existing copper and has no test with a pre-routed board.
- The baseline-versus-candidate DRC preflight. This is good, and it is small enough to reimplement in our own scripts in the house style.

What it would cost or risk:

- The export step does not work on KiCad 10.0.8 without a manual GUI export, so the tool does not remove the step we would most like to automate. Our `pcbnew` access can already export a DSN.
- No support for the requirement that defines the job: existing tracks stay exactly where they are. The tool offers no control over it and no check of it.
- In-place board writes with no backup, followed by a full KiCad re-serialization. Git would be our only rollback.
- A skill that tells the agent not to edit boards as text, against our practice.
- 396 tools and roughly 60,000 tokens of tool catalog in the profiles that include routing, on a project releasing about four times a week from an unpinned `uvx` entry.
- Python 3.13, `uv`, and Docker (or a JAR we supply anyway) to install.

Recommendation: do not install it for this job. Drive Freerouting directly with a DSN exported through `pcbnew`, and borrow three things: the privacy flags, the idea of removing nets from the DSN network section to restrict routing, and the baseline-versus-candidate DRC comparison by violation identity with a per-net connectivity check.

Ratings:

| Aspect | Rating | Basis |
|---|---|---|
| (a) Quality of code | Medium | The code is typed, structured and defensive (argument-list subprocesses, path confinement, fail-closed errors), but the routing path carried three user-visible defects until last week, has a docstring that contradicts its behavior, and is tested only against mocks. |
| (b) Quality of the skill guidance | Low | `pcb-design` is an accurate tool index with a generic checklist and contains no routing or placement method. |
| (c) Safety | Medium | Read-only by default, no shell, telemetry off, no hooks; against that, in-place board rewrites without backup in write mode, an unpinned `uvx` launch, a Docker image pulled by tag, and a large optional network surface. |
| (d) Maintenance health | Medium | Extremely active and responsive (issues closed in two days, CI green), but under six months old, effectively one maintainer, and changing at a rate of 37 releases this month. |

## UNVERIFIED items

1. Whether KiCad's Specctra exporter marks existing tracks as `protect` in the DSN (from memory).
2. Whether a Freerouting SES repeats pre-existing protected wires, and therefore whether the tool's importer would duplicate them.
3. How Freerouting treats `(wiring ...)` entries whose net was removed from `(network ...)` by `exclude_nets`.
4. Whether re-applying an SES after the `kicad-cli pcb upgrade` rewrite duplicates the routing (inference from the single-line UUID filter).
5. Whether Freerouting 2.1.0 or 2.5.0 honors each of the five privacy flags.
6. Why PyPI releases before 3.13.0 no longer exist, and the project's history before 2026-05-31.
7. Whether `uvx` would fetch Python 3.13 on this machine.
8. Any runtime behavior at all: nothing was executed.

## Not checked

- The published wheel's contents against the repository (only PyPI metadata was read).
- The cloud relay, the npm package, the KiCad Companion plugin's behavior, and the TypeScript applications.
- The other four skills (`kicad-design-review`, `fabrication-output`, `schematic-review`, `visual-excellence`) and `wired-subcircuit-design` beyond confirming they exist.
- The 24 runtime dependencies for known vulnerabilities.
- The body of the IPC write path (`pcb_add_track`, `pcb_add_tracks_bulk`).
- Individual comments on issue #1394 (14 comments).

---

**Summary.** kicad-mcp-pro is a 396-tool, AGPL-licensed KiCad MCP server that is under six months old and maintained by one person at about four releases a week. Its Freerouting path would not do the job at hand: on KiCad 10.0.8 it cannot export the DSN without a manual GUI step, it has no control that keeps existing tracks fixed and only an exclusion list for nets, it imports the session with its own text writer that appends to the board in place without a backup, and it leaves DRC to the caller. Its `pcb-design` skill is a tool index with no routing method and forbids the text editing this group relies on. The pieces worth taking are small enough to copy as ideas: the five Freerouting privacy flags, net removal from the DSN to restrict routing, and a baseline-versus-candidate `kicad-cli` DRC that compares violations by identity and connectivity by net. The recommendation is to drive Freerouting directly.
