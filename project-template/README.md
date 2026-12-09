# {{PROJECT_NAME}}

## Blueprint

{{Two to five sentences: what this project is, who it serves, and the main
flow from input to result. A small text diagram is welcome.}}

What works today: `CURRENT_VERSION.md`. Where work stands:
`CURRENT_WORKING_STATUS.md`.

## Navigation map

Follow the map to one area and read that area's `README.md`. Read code only
when the README is not enough. Every top-level directory has a row here.

| Path | Responsible for | Read |
| --- | --- | --- |
| `AGENTS.md` (via `CLAUDE.md`) | Rules for AI agents, documentation triggers | itself |
| `CURRENT_VERSION.md` | What the program can do, at what verification level | itself |
| `CURRENT_WORKING_STATUS.md` | Handoff: current goal, latest verification, next actions | itself |
| `docs/` | Architecture, operations, testing, designs, decisions (ADRs) | `docs/README.md` |
| `templates/` | Blank forms for READMEs, designs, ADRs | `templates/README.md` |
| `tools/` | Project maintenance scripts (documentation checker) | `tools/README.md` |
| `.claude/` | Claude Code stop hook and `/handoff` skill | `.claude/skills/handoff/SKILL.md` |
| `secret.example.json` | Shape of the gitignored `secret.json` | `docs/operations.md` |
| {{`src/<package>/`}} | {{All program code, one directory per module}} | {{`src/<package>/README.md`}} |

## Documentation map

Each fact has one home. Other files link to it and never copy it.

| File | Owns | Never contains |
| --- | --- | --- |
| `README.md` | Blueprint and the navigation map | Setup steps, feature inventories, module internals |
| `AGENTS.md` | Agent rules and documentation triggers | Status, package tree |
| `CLAUDE.md` | Loads `AGENTS.md` for Claude Code | Anything else |
| `CURRENT_VERSION.md` | All implementation status and limitations | Plans, session notes |
| `CURRENT_WORKING_STATUS.md` | Handoff: goal, WIP, blockers, latest verification, next actions | History, feature lists |
| `docs/` | Map in `docs/README.md` | — |
| Area `README.md` | That directory's or module's contract | Implementation status |

General engineering rules: `~/.claude/constitution.md` (not in this repo).
