# Sources log: KiCAD-MCP-Server (mixelpixx), 2026-11-25

Every URL, API call and file read, dead ends included.

Repository HEAD read: 2e0ae6cf8c37ff339e66c88e5f0a700098cde206 (committer date 2026-11-24T23:44:30Z).

| # | Call or URL | Result |
|---|---|---|
| 1 | `gh api repos/mixelpixx/KiCAD-MCP-Server` | OK: metadata (stars 3540, forks 479, MIT, created 2025-04-26, pushed 2026-11-24) |
| 2 | `gh api repos/mixelpixx/KiCAD-MCP-Server/languages` | OK: Python 5161028 B, TypeScript 746324 B, PowerShell 45666 B, Shell 35447 B, JavaScript 28577 B |
| 3 | `gh api repos/.../git/trees/HEAD?recursive=1` | OK: 537 blobs, not truncated |
| 4 | `gh api repos/.../commits/HEAD` | OK: sha above |
| 5 | `gh api repos/.../releases --paginate` | OK: 12 releases, v2.3.0 (2026-07-03) to v2.9.0 (2026-11-12) |
| 6 | `gh api repos/.../tags --paginate` | OK: same 12 tags |
| 7 | `gh api repos/.../contributors --paginate` | OK: 60 logins listed |
| 8 | `gh api search/issues q=repo:... is:issue is:open / is:closed / is:pr ...` | OK: issues 7 open, 131 closed; PRs 11 open, 432 closed; "routing" 12; "IPC" 15; "freerouting" 10; "KiCad 10" 93 (loose text match) |
| 9 | `gh api -H "Accept: application/vnd.github.raw" repos/.../contents/<path>?ref=2e0ae6c` for 43 files (README.md, package.json, pyproject.toml, requirements*.txt, .env.example, setup-linux.sh, scripts/install-linux.sh, src/prompts/*.ts, src/tools/routing.ts, src/tools/freerouting.ts, src/server.ts, python/commands/{freerouting,routing,design_rules,placement_optimizer}.py, python/kicad_api/{ipc_backend,factory,swig_backend}.py, python/utils/{kicad_cli,seven_zip,kicad_process}.py, download_jlcpcb.py, docs/{FREEROUTING_GUIDE,IPC_BACKEND_STATUS,ROUTING_TOOLS_REFERENCE,PCB_DESIGN_WORKFLOW,KNOWN_ISSUES,ROADMAP,STATUS_SUMMARY,HEADLESS_AUTHORING,GUI_DRIVER_SPEC,LINUX_COMPATIBILITY_AUDIT,REALTIME_WORKFLOW}.md, .github/workflows/{ci,release}.yml, pytest.ini) | OK: all fetched as text into the session scratchpad; none executed |
| 10 | Read in full: package.json, pyproject.toml, requirements.txt, python/requirements.txt, .env.example, src/prompts/routing.ts, docs/FREEROUTING_GUIDE.md, src/tools/freerouting.ts | OK |
| 11 | Read in part: python/commands/freerouting.py lines 1-44, 186-336, 416-446, 524-534, 965-1072, 1268-1300, 1394-1660, 1855-1980 | OK |
| 12 | Read in part: python/commands/routing.py lines 689-960; src/tools/routing.ts lines 28-66, 590-620 and tool-name index | OK |
| 13 | grep over fetched files for "push and shove", "shove", "interactive router", "PNS", "run_action" | No router invocation found; one hit, docs/GUI_DRIVER_SPEC.md line 76 |
| 14 | Read in part: python/kicad_api/ipc_backend.py lines 270-286, 1316-1384 and def index | OK |
| 15 | Read in full: docs/IPC_BACKEND_STATUS.md, src/prompts/design.ts, docs/PCB_DESIGN_WORKFLOW.md | OK |
| 16 | Read in part: README.md lines 1-124, 285-297, 797-822, 937-957, 1016-1024, 1108-1240; heading index; version grep | OK |
| 17 | Scanned by grep only: docs/ROUTING_TOOLS_REFERENCE.md, python/commands/design_rules.py (run_drc region), python/utils/kicad_cli.py, src/server.ts, python/commands/jlcpcb_downloader.py, python/utils/seven_zip.py, python/utils/kicad_process.py, scripts/install-linux.sh, setup-linux.sh, gui_driver_plugin/plugins/listener.py, python/commands/gui_driver.py | OK |
| 18 | `gh api search/code q="<term> repo:..."` for telemetry, analytics, posthog, sentry, urlopen, requests.get, requests.post, urlretrieve, shell=True, os.system, listen(, eval(, wmctrl, xdotool, pyautogui, curl, sudo, backup, shove | OK. Zero hits: posthog, urlopen, urlretrieve, shell=True, os.system, listen(, eval(, wmctrl, xdotool, pyautogui. GitHub code search is an index and may be incomplete |
| 19 | Fetched second batch: python/commands/{jlcpcb_downloader,gui_driver,jlcsearch,project}.py, gui_driver_plugin/plugins/listener.py, src/{index,kicad-server}.ts, src/tools/{gui-driver,operating-mode}.ts, docs/gui_destructive_seed.txt, python/kicad_interface.py | OK |
| 20 | Read in part: python/kicad_interface.py lines 869-912, 1436-1470, 1902-1996 | OK |
| 21 | `gh api repos/.../commits?since=2026-05-25` paginated | OK: 948 commits by month; author counts |
| 22 | `gh api repos/.../commits?per_page=1 -i` (Link header) and `...&page=1366` | OK: 1366 commits; oldest reachable commit dated 2025-10-26, later than repository creation 2025-04-26 (unexplained) |
| 23 | `gh api repos/.../stats/participation` | OK: 52 weekly totals |
| 24 | `gh api search/code` for "20260206", "20260101", "kicad_pcb (version" | 0; 25; 7 |
| 25 | `gh api search/issues` for routing in:title, IPC in:title, freerouting, autoroute, open issues | OK |
| 26 | `gh api repos/.../actions/runs?per_page=8&branch=main` | OK: 8 of 8 latest runs "success" |
| 27 | Fetched tests/test_autoroute_keeps_left_out_routing.py (read lines 1-60) and tests/test_freerouting.py (counted test functions: 40) | OK |
| 28 | `gh api repos/.../issues/249`, `.../issues/412` | OK |
| 29 | `gh api repos/.../contents/.github`, `.../contents/SECURITY.md` | No SECURITY.md (404); no dependabot file in .github |
| 30 | `curl https://pypi.org/pypi/kicad-python/json` (metadata only) | OK: latest 0.9.0, uploaded 2026-11-24 |
| 31 | Tree search for skill/CLAUDE/AGENTS/.claude/.cursor paths | Only config/claude-desktop-config.json; no skill files |
| 32 | grep prompt names in src/prompts/component.ts and footprint.ts; read component.ts lines 20-80 | OK; remainder of those two files not read |
| 33 | WebSearch "KiCad IPC API kicad-python interactive router push and shove ..." | Dead end: no source states whether the IPC API exposes the router |
| 34 | WebSearch "mixelpixx KiCAD-MCP-Server review autoroute Freerouting experience" | Dead end: no independent user reviews found; only directory listings and the README |

Not fetched or not read: CHANGELOG.md (236 kB), docs/TOOL_INVENTORY.md, docs/KNOWN_ISSUES.md (fetched, not read), docs/ROADMAP.md (fetched, not read), docs/HEADLESS_AUTHORING.md (fetched, not read), python/commands/placement_optimizer.py (fetched, not read), Windows and macOS setup scripts, all schematic code, package-lock.json, most of tests/.
