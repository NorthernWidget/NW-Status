# Sources log: kicad-mcp-pro evaluation (2026-11-25)

Every URL, API call and file read, dead ends included.

All repository reads are pinned to commit 8a50c938a4011b45036ba249afef492c9e18a243 (main, committer date 2026-11-24T21:56:25Z) unless noted.

| # | Call or URL | Result |
|---|---|---|
| 1 | `gh api repos/oaslananka/kicad-mcp-pro` | OK: metadata (stars 235, forks 42, AGPL-3.0, created 2026-05-31) |
| 2 | `gh api repos/oaslananka/kicad-mcp-pro/languages` | OK |
| 3 | `https://pypi.org/pypi/kicad-mcp-pro/json` | OK: version 4.22.6, 92 releases, dependency list |
| 4 | `gh api repos/oaslananka/kicad-mcp-pro/git/trees/main?recursive=1` | OK: 2887 files, not truncated |
| 5 | `gh api repos/.../commits/main` | OK: sha 8a50c938 |
| 6 | contents: `skills/pcb-design/SKILL.md` | OK, read in full (153 lines) |
| 7 | contents: `.claude-plugin/plugin.json`, `.mcp.json`, `plugin.json`, `mcp.json` | OK |
| 8 | contents: `pyproject.toml`, `README.md`, `compatibility.yaml`, `SECURITY.md`, `LICENSING.md`, `AGENTS.md`, `docs/agents/claude-code.md`, `integrations/claude-code/README.md`, `integrations/common/install-kicad-mcp.mjs`, `integrations/claude-code/install.mjs` | OK |
| 9 | contents: `.env.example` | fetched (file name collided in first pass; refetched later if needed) |
| 10 | contents: `src/kicad_mcp/utils/freerouting.py`, `routing/autorouter.py`, `routing/ses_apply.py`, `routing/specctra_staging.py`, `tools/routing_autorouter.py`, `tools/routing_ses_apply.py`, `tools/routing_specctra_staging.py`, `tools/routing.py`, `tools/router.py`, `pcb/offline_route_tracks.py`, `pcb/route_drc_preflight.py`, `utils/telemetry.py`, `config.py`, `path_safety.py`, `Dockerfile`, `docker-compose.yml`, `skills/drc-check/SKILL.md`, `skills/wired-subcircuit-design/SKILL.md` | OK |
| 11 | `gh api repos/oaslananka/kicad-mcp-pro/tarball/8a50c938...` saved and extracted to scratchpad for grep only; nothing executed | OK (6.6 MB) |
| 12 | tarball: `src/kicad_mcp/utils/router_core.py` (294 lines, read in full) | OK |
| 13 | tarball: `src/kicad_mcp/discovery.py` lines 225-262 | OK |
| 14 | local `kicad-cli version`, `kicad-cli pcb --help`, `kicad-cli pcb export --help` (KiCad's own binary, not the tool) | OK: 10.0.8; no `specctra` subcommand |
| 15 | tarball grep: `ExportSpecctraDSN`, `ImportSpecctraSES`, `import pcbnew` in `src` and `packages` | one hit: `packages/kicad-plugin/kicad_mcp_companion.py:17` (KiCad action plugin); none in `src` |
| 16 | tarball grep: Freerouting download URLs in `src` | no hits |
| 17 | tarball: `src/kicad_mcp/tools/pcb.py` lines 1285-1345 | OK |
| 18 | tarball: `src/kicad_mcp/file_formats.py` lines 60-175 | OK |
| 19 | tarball: `docs/privacy.md` | OK |
| 20 | tarball grep: `shell=True`, `os.system`, `os.popen` in `src`, `packages` | no hits |
| 21 | tarball grep: network libraries and all URLs in `src/**/*.py` | OK |
| 22 | tarball: `src/kicad_mcp/config.py` (grep), `utils/telemetry.py` (grep) | OK |
| 23 | tarball: `README.md` (grep), `compatibility.yaml` lines 1-60, `docs/adr/0007-...md` lines 1-60 | OK |
| 24 | tarball: `routing/path_planner.py` 1-60 and outline, `tools/routing_manual_tracks.py` 655-760, `pcb/route_drc_preflight.py` 1-40 and 150-250, `validation/drc_report.py` 220-260 | OK |
| 25 | tarball: `tests/unit/test_router_core.py`, `test_freerouting*.py` (test names), `tests/integration/test_routing_tools.py` (grep) | OK: Freerouting is mocked |
| 26 | tarball grep: `(version ...)` over all `.kicad_pcb` | OK: 2 fixtures at 20260206 |
| 27 | tarball: `.github/workflows/` listing; grep for `freerouting` in workflows | 47 files; no hits |
| 28 | tarball grep: `protect`, `fixed`, `existing track`, `keep existing` in `freerouting.py`, `router_core.py`, `routing/autorouter.py` | no hits |
| 29 | `gh api repos/.../contributors?per_page=100` | OK: 14 accounts, 9 of type User |
| 30 | `gh api -i repos/.../commits?per_page=1` (and with `since=2026-05-25`) | OK: 1750 commits both ways |
| 31 | `gh api repos/.../commits?per_page=1&page=1750` | OK: first commit 4b5653b8, 2026-05-31 |
| 32 | `gh api search/issues` with eight queries (open, closed, PRs, routing, freerouting, autoroute, route in title) | OK |
| 33 | `gh api repos/.../releases?per_page=100` pages 1 and 2 | 100 per page; total GitHub release count not paged to the end (dead end, PyPI used instead) |
| 34 | `gh api repos/.../tags?per_page=100` | 100 on first page; not paged further |
| 35 | `gh api search/issues` listing for freerouting OR autoroute OR specctra; open issues; author tally over 4 pages | OK |
| 36 | `gh api repos/.../issues/1785`, `/1784`, `/1394` | OK, bodies read (first 5000 characters of #1394) |
| 37 | tarball: `skills/drc-check/SKILL.md` (read in full); `diff -q` of five `pcb-design` copies | OK: identical |
| 38 | tarball: `docs/tools-reference.generated.md` (grep; 396 tool rows); script cross-check of skill tool names | OK |
| 39 | tarball: `docs/evidence/progressive-disclosure-profile-snapshot.json` | OK |
| 40 | tarball: `integrations/common/install-kicad-mcp.mjs` (grep only), `lefthook.yml` (head), `.claude-plugin/` listing | OK |
| 41 | local `python3 --version`, `which docker java uv uvx` | Python 3.12.3; only java found |
| 42 | tarball: `CHANGELOG.md` headings; `pyproject.toml` coverage setting; `.github/workflows/ci.yml` job names | OK |
| 43 | `gh api repos/.../actions/runs?branch=main&per_page=8` | OK: all success |
| 44 | tarball: `src/kicad_mcp/tools/router.py` (grep), `tools/metadata.py` 130-155 | OK |
| 45 | WebSearch: `"kicad-mcp-pro" oaslananka review Freerouting KiCad MCP` | No independent review found. Results: PyPI version pages (1.0.5 to 3.25.0), https://github.com/oaslananka/kicad-mcp-pro, https://oaslananka.github.io/kicad-mcp-pro, https://glama.ai/mcp/servers/oaslananka/kicad-mcp-pro, https://dev.to/oaslananka/i-built-kicad-mcp-pro-an-open-source-mcp-server-for-ai-assisted-kicad-workflows-3jn6 (author's own post; not opened) |
| 46 | `https://pypi.org/pypi/kicad-mcp-pro/{1.0.5,2.3.0,3.0.1,3.12.0}/json` | 404 for all four (dead end) |
| 47 | `https://pypi.org/simple/kicad-mcp-pro/` (JSON) | OK: 92 versions, earliest file 2026-06-21 |
| 48 | Glama listing, GitHub Pages documentation site, dev.to post | not opened |
| 49 | Other skills (`kicad-design-review`, `fabrication-output`, `schematic-review`, `visual-excellence`, `wired-subcircuit-design`) | fetched or present in tarball, not read in full |
