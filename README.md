# vibe-foundation

A documentation and rules foundation for long-lived projects built mostly by AI
coding agents. It keeps a project understandable after hundreds of agent
sessions by giving every fact exactly one home, and by checking that
mechanically instead of trusting agents to remember.

It is for heavy, long-running projects. It is deliberately too much structure
for small scripts.

## What is in here

| Path | Purpose |
| --- | --- |
| `user-level/CLAUDE.md` | Short personal defaults, installed to `~/.claude/CLAUDE.md`; loads in every session |
| `user-level/constitution.md` | General engineering rules, labeled MUST or TARGET, installed to `~/.claude/constitution.md`; read on demand |
| `project-template/` | Copied into each new project |
| `LESSONS.md` | Every rule added because something went wrong, and what went wrong |

## How the pieces fit

```text
~/.claude/CLAUDE.md          always loaded, every project, ~25 lines
~/.claude/constitution.md    read section by section, only when needed

<project>/CLAUDE.md          "@AGENTS.md"
<project>/AGENTS.md          always loaded: session procedure, hard rules,
                             documentation trigger table, project rules
<project>/README.md          human setup + the documentation map
<project>/CURRENT_VERSION.md           the only home of implementation status
<project>/CURRENT_WORKING_STATUS.md    handoff: where work stands right now
<project>/docs/ ...          architecture, testing, designs, decisions
<project>/templates/         blank module README, design, ADR
<project>/tools/check_docs.py          mechanical checks
<project>/.claude/settings.json        runs the checker when the agent stops
<project>/.claude/skills/handoff/      /handoff end-of-session procedure
```

Instructions alone are followed most of the time, not every time. So the
structure is held by four layers, weakest to strongest:

1. **Trigger table** in `AGENTS.md`: "you did X → update exactly Y".
   Concrete if-then rules are followed far more reliably than principles.
2. **Templates**: new module READMEs, designs, and ADRs are copied, not invented.
3. **`/handoff` skill**: one command runs the end-of-session checklist.
4. **Stop hook + `check_docs.py`**: when the agent tries to finish, missing
   files, dead paths, unfilled placeholders, status words in module READMEs,
   modules without READMEs, an overlong handoff, and documents missing from the
   map are reported back, and the agent must fix them. It blocks once, then
   lets the agent stop, so it cannot loop.

## Install (once per machine)

Copy `user-level/CLAUDE.md` to `~/.claude/CLAUDE.md` and
`user-level/constitution.md` to `~/.claude/constitution.md`. If you already
have a `~/.claude/CLAUDE.md`, merge instead of overwriting.

Cursor, Codex, and cloud agents do not read `~/.claude/`. In those tools the
project's `AGENTS.md` still applies, but the constitution is not visible.

## Start a new project

1. Copy the **contents** of `project-template/` (not the folder itself, and
   nothing else from this repository) into the new project folder, including
   the hidden `.claude/` and `.gitignore`. `AGENTS.md`, `CLAUDE.md`, and
   `.claude/` must sit directly in the folder you open Claude Code in, or none
   of the rules, hook, or skill load. Do not copy `user-level/`, `LESSONS.md`,
   or this README into a project. Name the folder after the project, not a
   version; versions live in `CURRENT_VERSION.md` and git tags.
2. `git init`. The handoff file relies on git being the history.
3. Replace every `{{placeholder}}`. Set `COMPOSITION_ROOT` in `AGENTS.md` once
   you know it.
4. Edit the settings block at the top of `tools/check_docs.py`
   (`MODULE_PARENTS` for your source layout, `RUNTIME_PATH_PREFIXES`).
   On macOS/Linux, change `python` to `python3` in `.claude/settings.json`.
5. Run `python tools/check_docs.py` until it reports OK. Commit.

## Working with agents

You do not need to tell an agent to read the rules; `CLAUDE.md` loads
`AGENTS.md` automatically. Spend your prompt on the task instead:

```text
Goal: <what should be true when you are done>.
Scope: <modules you may touch>; do not change <X>.
Constraints: <anything unusual>.
Done means: <tests pass / behavior observable / design written>.
Discuss the plan with me before editing if it crosses module boundaries.
Finish with /handoff.
```

Avoid "read all of the constitution and follow every rule in detail": it
forces the agent to load everything every time, which is exactly what
progressive reading exists to prevent.

## Evolving this foundation

When a rule fails or a new failure appears in a real project, add an entry to
`LESSONS.md` first, then change the rule or the checker here, bump the version
in `constitution.md` and `AGENTS.md`, and reinstall. Projects record which
version they started from in the first line of their `AGENTS.md`.
