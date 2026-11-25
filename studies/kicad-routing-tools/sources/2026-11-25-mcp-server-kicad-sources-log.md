# Sources log: mcp-server-kicad evaluation (2026-11-25)

Every URL, API call and file read, dead ends included.

All repository files were read at commit f972bfb2d340eeb6b7e5d8a95881e88059d5a494 (HEAD of main, committer date 2026-10-23T08:57:07Z) through `gh api repos/ProductOfAmerica/mcp-server-kicad/contents/PATH?ref=<sha>` with the raw media type. Nothing was installed or executed.

| # | Source | Result |
|---|--------|--------|
| 1 | https://pypi.org/pypi/mcp-server-kicad/json | OK: version 0.21.1, 68 releases, repo URL, dependencies |
| 2 | gh api repos/ProductOfAmerica/mcp-server-kicad | OK: stars, dates, description, license |
| 3 | gh api repos/.../languages | OK |
| 4 | gh api repos/.../contributors | OK |
| 5 | gh api repos/.../git/trees/HEAD?recursive=1 | OK: 525 entries, not truncated |
| 6 | gh api repos/.../commits/HEAD | OK |
| 7 | contents: README.md | read |
| 8 | contents: .claude-plugin/plugin.json, .claude-plugin/marketplace.json, .mcp.json | read in full |
| 9 | contents: hooks/hooks.json, hooks/session-start | read in full |
| 10 | contents: pyproject.toml, SECURITY.md, NOTICE, server.json, mcpb/manifest.json | read in full |
| 11 | contents: mcp_server_kicad/server.py | read in full |
| 12 | contents: mcp_server_kicad/_freerouting.py | read in full (522 lines) |
| 13 | contents: mcp_server_kicad/pcb.py | lines 5340-5747 read in full (autoroute_pcb and helpers); rest grepped |
| 14 | contents: skills/pcb-layout/SKILL.md | read in full (402 lines) |
| 15 | contents: mcp_server_kicad/_shared.py | lines 990-1260 read (_find_on_path, _run_cli, _run_pcbnew); rest grepped |
| 16 | contents: README.md | lines 28-53, 75-162, 229-302, 515-538 read; headings and keyword grep for the rest |
| 17 | contents: docs/adr-routing-safety.md | first 40 lines: it concerns SCHEMATIC wire routing (wire_pins_to_net, connect_pins), not PCB routing |
| 18 | gh api search/code (q = urlopen, "import requests", httpx, socket, telemetry, shell=True, "import pcbnew", kipy; repo-scoped) | OK; search is fuzzy, used only to locate files. kipy: zero hits |
| 19 | gh api repos/KiCad/kicad-source-mirror/git/matching-refs/tags/10.0 | OK: tags through 10.0.8 exist |
| 20 | KiCad/kicad-source-mirror @10.0.7: pcbnew/specctra_import_export/specctra_export.cpp | lines 1575-1680 read |
| 21 | KiCad/kicad-source-mirror @10.0.7: pcbnew/specctra_import_export/specctra_import.cpp | lines 370-412 read, grep for lock handling |
| 22 | KiCad/kicad-source-mirror @10.0.7: pcbnew/python/scripting/pcbnew_scripting_helpers.cpp | ExportSpecctraDSN / ImportSpecctraSES wrappers read. NOT read at tag 10.0.8 |
| 23 | gh api search/issues (repo-scoped: open issues, closed issues, PRs, and q = autoroute, freerouting, route) | OK: 0 open issues, 58 closed issues, 102 PRs |
| 24 | gh api repos/.../commits (paginated, all of main) | OK: commits by month |
| 25 | gh api repos/.../branches, repos/.../releases?per_page=5 | OK |
| 26 | https://pypi.org/pypi/mcp-server-kicad/json (second read, releases by month) | OK |
| 27 | contents: .github/workflows/ci.yml | first 120 lines read |
| 28 | contents: .github/workflows/kicad-suite.yml, nightly.yml | grepped only (KiCad series, Java, pytest) |
| 29 | contents: tests/test_freerouting.py | test names listed; lines 618-660 read |
| 30 | contents: tests/test_pcb_write_tools.py | grepped for autoroute_pcb tests and their mocks |
| 31 | gh api repos/.../actions/runs?per_page=12 | OK |
| 32 | contents: skills/using-kicad/SKILL.md | grepped; lines 1-32 region and tool lists seen, not read in full |
| 33 | contents: skills/verification/SKILL.md | lines 289-346 (DRC workflow) read; rest grepped |
| 34 | contents: CLAUDE.md | grepped for freerouting and autoroute only |
| 35 | gh api search/code q=autoroute_pcb, q=20260206 (repo-scoped) | OK: 20260206 appears in 14 files (tests and docs/adr-cst-substrate.md among those listed) |
| 36 | gh api repos/freerouting/freerouting/releases, releases/tags/v2.5.0 | OK: v2.5.0 published 2026-10-05; jar 64599107 bytes; GitHub digest matches the pin |
| 37 | freerouting/freerouting @v2.5.0: docs/command_line_arguments.md, docs/settings.md | flags -de -do -mp -mt -inc read; settings.md grepped |
| 38 | KiCad/kicad-source-mirror @10.0.7: specctra_export.cpp | grepped for keepout and net class width handling (lines 853-930, 1173-1174, 1311-1315 seen as grep hits only) |

## Dead ends and things not done

- WebSearch and WebFetch were not used. No third-party reviews, download statistics or forum reports were looked up.
- Not read: schematic.py, symbol.py, footprint.py, _connectivity.py, _netlist_import.py, models.py, _cst.py body, most of pcb.py and project.py (grepped only), release.yml, windows.yml, macos-discovery.yml, agents/*.md, the circuit-design, schematic-plan and schematic-design skills, docs/adr-cst-substrate.md, tools/routing_harness (it concerns schematic wiring).
- KiCad source was read at tag 10.0.7, not 10.0.8.
- First attempt to print `.claude-plugin__plugin.json` failed because of my own filename mangling; the files were then read under the correct names.
