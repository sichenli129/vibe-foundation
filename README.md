# vibe-foundation

A documentation and rules foundation for long-lived projects built mostly by AI
coding agents. It keeps a project understandable after hundreds of agent
sessions by giving every fact exactly one home, and by checking that
mechanically instead of trusting agents to remember.

In a first benchmark on a real project, agents working with its maps used
**35% fewer input tokens** (34% lower cost) and answered **12 of 12**
questions correctly, against 8 of 12 without them
([details and limits](#does-it-save-tokens-a-first-measurement)).

It is for heavy, long-running projects. It is deliberately too much structure
for small scripts.

## The problem

AI coding agents are fast at the start of a project and get worse as it grows.
Each session starts with no memory, so the agent either reads the whole
repository (more tokens every week, and details still slip through) or guesses.
Over many sessions the same fact ends up written in three places, two of them
stale; status notes say "implemented" for code that is a stub; documents point
to files that no longer exist; and rules written for one tool are invisible in
another. Asking the agent to "be tidy" works most of the time, which is not
enough when there are hundreds of sessions.

## The approach

- **One home per fact.** Every kind of information (rules, status, handoff,
  architecture, decisions) has exactly one owning file. Other files link to it
  instead of copying it, so nothing can silently go stale.
- **Progressive reading.** An agent starts from a short rule file and a
  handoff note, then reads only what the task touches. Context cost stays
  roughly flat as the project grows, instead of growing with it.
- **Enforcement, not just instructions.** Concrete if-then triggers, copied
  templates, a `/handoff` skill, and a stop hook that runs a checker
  (`check_docs.py`) and sends the agent back to fix what it broke.
- **Rules backed by evidence.** Every rule in [`LESSONS.md`](LESSONS.md) traces
  to a failure observed in a real agent-built project. A rule without a lesson
  is a guess.

### Example: what the checker catches

On a real prototype (Azuki, a companion chatbot an agent built in minutes),
the documentation review found implementation status written in two places,
a `docs/design/` folder referenced four times that did not exist, and a root
file missing from the documentation map. Each of these is now a mechanical
check. In a small demo project seeded with the same mistakes, the checker
reports:

```text
$ python tools/check_docs.py
Documentation check found 3 problem(s):
- docs/architecture.md:36: mentions missing path `docs/design/memory.md`
- src/memory/README.md:3: status word 'not implemented' in a module README; implementation status belongs only in CURRENT_VERSION.md
- README.md documentation map does not mention persona.txt
```

Run as a stop hook, this report goes back to the agent, which fixes the
problems before the session ends.

## Does it save tokens? A first measurement

On 2026-12-14, fresh Claude Code agents (Sonnet, `claude -p`, read-only tools)
answered 4 questions about [amberMemory](https://github.com/sichenli129/amberMemory)
(about 300 files), 3 times each, on two copies of the same code:

- **with maps:** the project as it is (root `CLAUDE.md` map and reading rule,
  folder maps)
- **without maps:** the same code with `CLAUDE.md`, the folder `README.md` maps
  and the `__init__.py` docstrings removed

| | Input tokens (12 runs) | Cost | Correct answers |
| --- | ---: | ---: | ---: |
| With maps | 1,091,870 | $0.91 | **12 / 12** |
| Without maps | 1,676,120 | $1.36 | 8 / 12 |
| Difference | **35% fewer** | 34% less | |

| Task | With maps (median input tokens) | Without maps | Note |
| --- | ---: | ---: | --- |
| T1 Where is the prompt hook's time limit set? | 67,978 | 64,782 | Same cost, but all 3 runs without maps named the client-side timeout in `scripts/hook_client.py` instead of the server's deadline |
| T2 Which file refuses to store secrets? | 48,443 | 130,370 | One run without maps read 426k tokens and still named the wrong file |
| T3 Where does the Librarian page keep unsent text? | 49,321 | 41,826 | Easy to find by search; the always-loaded map (about 7k tokens) made this slightly more expensive |
| T4 Trace the `forget` tool across modules | 166,679 | 235,966 | Large variation between runs |

What this shows, and what it does not:

- The maps helped most, in tokens and in correctness, when the right file was
  hard to find by searching (T1, T2). On a task that search solves easily (T3),
  the always-loaded map is a small extra cost.
- Much of the total gap comes from one expensive run (T2, run 3). Without it,
  the maps still used about 16% fewer input tokens.
- This is a small sample: one project, one model, 3 runs per task, 24 runs in
  total ($2.27). Correctness is checked by looking for expected file and symbol
  names in each answer, which is a rough check, and T1's question can be read
  as asking about either timeout. The direction is clear; the exact percentages
  would move with more runs.

The script, the tasks and the per-run results are in
[`benchmarks/`](benchmarks/), so the test can be repeated on any project.

## Used in practice: amberMemory

[amberMemory](https://github.com/sichenli129/amberMemory) is a personal
long-term memory server for AI agents (MCP server, SQLite store, desktop
control UI), about 300 files, built with Claude Code from 2026-11-17 on top of
these ideas. It is an adaptation, not a copy of the template, and the
differences are lessons in their own right (see [`LESSONS.md`](LESSONS.md)).

| Idea from vibe-foundation | How amberMemory applies it |
| --- | --- |
| Progressive reading | `CLAUDE.md` is a one-page map with a binding reading rule: read it, then only the map of the area the task touches, then only the files that map points to |
| One home per fact | Every folder has its own map (a `README.md`, or a package's `__init__.py` docstring); maps link to each other and never copy |
| Enforcement, not just instructions | `tests/test_code_maps.py` fails the suite on a file over 400 lines, a file missing from its folder's map, or a module without a docstring; `tests/test_boundaries.py` checks what may import what |
| Honest verification | The README separates measured results (on synthetic data) from known limits |
| Secrets and runtime data out of the repo | Runtime data lives in a separate folder; tests use temporary folders only |
| Design records separate from code | `design/` holds the plan, approved design, settled topics and an "as built" record per milestone |

Checked on 2026-12-08: the structure and boundary tests (534 tests, including
the store's own suite) pass, and the largest code file is 383 lines.

What it does not use: `AGENTS.md`, `CURRENT_VERSION.md`, the handoff file,
`check_docs.py`, and the `/handoff` skill. Its status lives in a short section
of `CLAUDE.md` instead.

## Used in practice: amberVideo

## Next application: amberPokemon

**amberPokemon** applies vibe-foundation to reinforcement learning for
Pokémon Champions singles. Each player brings six Pokémon and picks three.
The first milestone uses random agents to verify local Showdown battles
and deterministic replay before training begins.

The project keeps experiment configuration, seeds and simulator revisions
separate from handoff notes. Its testing rules also require checking that
policies cannot see unrevealed opponent information.

## What is in here

| Path | Purpose |
| --- | --- |
| `user-level/CLAUDE.md` | Short personal defaults, installed to `~/.claude/CLAUDE.md`; loads in every session |
| `user-level/constitution.md` | General engineering rules, labeled MUST or TARGET, installed to `~/.claude/constitution.md`; read on demand |
| `project-template/` | Copied into each new project |
| `LESSONS.md` | Every rule added because something went wrong, and what went wrong |
| `benchmarks/` | Token and correctness measurement: the same tasks with and without maps |

## How the pieces fit

```text
~/.claude/CLAUDE.md          always loaded, every project, ~25 lines
~/.claude/constitution.md    read section by section, only when needed

<project>/CLAUDE.md          "@AGENTS.md"
<project>/AGENTS.md          always loaded: session procedure, hard rules,
                             documentation trigger table, project rules
<project>/README.md          blueprint + navigation map: directory -> job -> README
<project>/CURRENT_VERSION.md           the only home of implementation status
<project>/CURRENT_WORKING_STATUS.md    handoff: where work stands right now
<project>/docs/README.md     map of docs: architecture, operations (setup/run),
                             testing, designs, decisions
<project>/<every dir>/README.md        that area's details; agents read only
                                       the one area a task touches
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
   modules or top-level directories without READMEs, source files over 300
   lines, an overlong handoff, documents missing from the maps, and foundation
   files copied into the project are reported back, and the agent must fix them. It blocks once, then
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
   the hidden `.claude/`, `.gitignore`, and `.gitattributes`. `AGENTS.md`, `CLAUDE.md`, and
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

## License

[MIT](LICENSE)
