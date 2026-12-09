# {{PROJECT_NAME}} — Agent Rules

Built from vibe-foundation 1.1.0. This is the only always-loaded rule file
(Claude Code loads it through `CLAUDE.md`; Codex and Cursor read it directly).
General rules live in `~/.claude/constitution.md`; this file wins for this
project. Section numbers (§) refer to that constitution.

## Start of every session

1. Read `CURRENT_WORKING_STATUS.md`. It says what to do next.
2. Use `README.md` as a navigation map: go to the area the task touches and
   read that area's `README.md`. Setup and run steps: `docs/operations.md`.
3. Read only the constitution sections the task needs (table at its top).
4. Before changing code: read the owning module README, the exact files you
   will change, their contracts, and their focused tests. Search for call
   sites before opening more files. Do not read the whole repository.
5. Documentation is a map, not proof. Check code and tests when behavior matters.

## Non-negotiable rules

- Dependencies point inward: channels/UI → application → domain contracts.
  Adapters implement contracts. Concrete wiring happens only in
  `{{COMPOSITION_ROOT}}`. (§1, §5)
- Never import another module's internals or read its private data. No shared
  mutable globals. (§1, §6)
- Importing a module has no side effects. (§1.6)
- Security and authorization uncertainty fails closed. (§1.8)
- Secrets never enter code, logs, prompts, commits, or fixtures. Each module
  gets only the secrets it needs. (§8)
- The default test command spends no money and touches no real accounts. A
  mock is never field proof. (§11)
- No unrelated cleanup inside a focused change.
- The root `README.md` holds only the blueprint and the maps. Every top-level
  directory and every module has its own `README.md`. No source file over the
  line limit in `tools/check_docs.py`; split by responsibility. (§4, §12)

## Documentation triggers

One home per fact (map: `README.md`). When you do the thing on the left, update
exactly the file on the right in the same change, and nothing else.

| You did this | Update this |
| --- | --- |
| Changed what the program can do, or its verification level | `CURRENT_VERSION.md` |
| Changed a module's public contract, owned data, config, failure behavior, or how to disable it | That module's `README.md` |
| Created a new module/package | Its `README.md`, copied from `templates/module-README.md`; its row in the module list of the directory that holds it; the diagram in `docs/architecture.md` |
| Created a new top-level directory | Its `README.md`; its row in the navigation map of `README.md` |
| Added, removed, or repurposed a file inside a directory whose README lists its files | That directory's `README.md` |
| Changed setup, run commands, or scheduled jobs | `docs/operations.md` |
| Changed dependency direction or a system flow | `docs/architecture.md` |
| Changed how to run tests or verify work | `docs/testing.md` |
| Started designing a new capability | `docs/design/<name>.md` from `templates/design.md` |
| Made a hard-to-reverse choice (storage, framework, protocol, security model) | `docs/decisions/NNNN-<slug>.md` from `templates/adr.md` |
| Added a top-level document | The maps in `README.md` |
| Added a `docs/` entry | The table in `docs/README.md` and the `docs/` row in `README.md` |
| Finished a session of meaningful work | `CURRENT_WORKING_STATUS.md`, via `/handoff` |
| Changed only internals, with no documented behavior affected | Nothing. No churn. |

Never write implementation status ("implemented", "placeholder", "not yet")
anywhere except `CURRENT_VERSION.md`. `tools/check_docs.py` enforces this and
runs automatically when you finish a response.

## Ask first

Discuss with the user before: large or cross-module changes, security or
privacy changes, new external services or dependencies, schema migrations, and
anything hard to reverse.

## Project-specific rules

Add rules that apply only to this project here. Promote constitution TARGETs to
MUST here when the project is ready for them.

- (none yet)
