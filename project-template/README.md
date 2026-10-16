# {{PROJECT_NAME}}

{{One or two sentences: what this project is.}}

## Current state

What the program does: `CURRENT_VERSION.md`. Where work stands:
`CURRENT_WORKING_STATUS.md`.

## Setup

1. {{Install steps.}}
2. Copy `secret.example.json` to `secret.json` and fill in the values.
   `secret.json` is gitignored and must never be committed.

## Run

```bash
{{run command}}
```

## Verify

```bash
python tools/check_docs.py
```

Test commands are in `docs/testing.md`.

## Documentation map

Each fact has one home. Other files link to it; they never copy it.

| File | Owns | Never contains |
| --- | --- | --- |
| `README.md` | Human setup and this map | Feature inventories, module internals |
| `AGENTS.md` | Agent rules and documentation triggers | Status, package tree |
| `CLAUDE.md` | Loads `AGENTS.md` for Claude Code | Anything else |
| `CURRENT_VERSION.md` | All implementation status and limitations | Plans, session notes |
| `CURRENT_WORKING_STATUS.md` | Handoff: goal, WIP, blockers, latest verification, next actions | History, feature lists |
| `docs/architecture.md` | Module index, dependency direction, flows | Status, module internals |
| `docs/testing.md` | How to verify work | Results, per-module details |
| `docs/design/` | How planned capabilities should work | Whether they work |
| `docs/decisions/` | Hard-to-reverse choices (ADRs) | Ordinary fixes |
| `templates/` | Blank forms for module READMEs, designs, ADRs | Real content |
| Module `README.md` | That module's contract | Implementation status |
| `tools/check_docs.py` | Mechanical checks of this structure | Project logic |
| `.claude/` | Stop hook and `/handoff` skill | Project rules |

General engineering rules: `~/.claude/constitution.md` (not in this repo).
