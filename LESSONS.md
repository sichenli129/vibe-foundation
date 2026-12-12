# Lessons

Each entry: what went wrong, where, and the rule or check it produced. Newest
first. This log is the evidence behind the rules; a rule without a lesson is
a guess.

## 2026-12-12 — amberPendant, project setup

1. **The foundation repository was cloned into the project folder a third
   time.** The new `amberPendant` folder was a `git clone` of vibe-foundation,
   so `AGENTS.md`, `CLAUDE.md` and `.claude/` sat inside `project-template/`
   and would not load, and the git remote pointed at vibe-foundation, so a
   push would have sent project code there. It was caught by an agent review
   before any work, not by the checker, because the checker lives inside
   `project-template/` and was never run from the project root.
   → The README already says to copy contents only; three repeats show that a
   sentence is not enough. Candidate: a `new_project` script that copies the
   template contents, runs `git init`, and refuses a folder whose git remote
   is vibe-foundation.

2. **The template assumed one codebase in one language.** A hardware project
   has a bridge (Python), future firmware (C++), and CAD owned by a
   non-programmer.
   → Handled in the project for now: firmware suffixes added to
   `CODE_SUFFIXES`, a `hardware/` area with an ownership rule, and the
   cross-codebase protocol given one home plus an ADR-on-change rule.
   Candidate for the template: firmware suffixes by default, and a
   "contracts between codebases" row in the trigger table.

## 2026-12-09 — amberVideo, layout review (version 1.1.0)

1. **The root README mixed setup with the map**, and several directories
   (`config/`, `tests/`, `tools/`, `templates/`) had no README. To change one
   setting an agent had to open code: the settings keys had no home at all.
   → The root `README.md` holds only a blueprint, a navigation map (directory
   → job → README), and the documentation map. Setup moves to
   `docs/operations.md`; `docs/README.md` maps `docs/`. Every top-level
   directory needs a README, which `check_docs.py` enforces.

2. **Nothing bounded the cost of reading one file.** Files were small, but no
   rule kept them that way.
   → Source files over 300 lines are reported by `check_docs.py` (a setting;
   generated files can be exempted). The constitution says to split by
   responsibility, never by count. The checker itself had to be trimmed to stay
   under the limit, which showed the check works.

3. **The foundation was copied into a project again** (`LESSONS.md`,
   `project-template/`, `user-level/`), repeating the first Azuki lesson. The
   checker caught it only indirectly, as 22 unrelated-looking errors.
   → `check_docs.py` now names these files directly and says to remove them.

4. **The module list lived in `docs/architecture.md`**, two hops away from
   the modules it described.
   → The module list lives in the README of the directory that holds the
   modules; `docs/architecture.md` keeps direction, flows, and data roots.

This adopts amberMemory's candidates 1 and 2 below (per-folder maps, a
file-size limit), reached independently in a second project. Not adopted yet:
"every file is on its folder's map" and "every module has a docstring".

Limitation: the checker proves each README exists, not that it is current.
The trigger table in `AGENTS.md` remains the only guard against stale READMEs.

## 2026-12-08 — amberMemory, first large project on these ideas

amberMemory (a memory server for agents, about 300 files) was built on
vibe-foundation's ideas rather than its template files. Reviewing it after
four milestones found:

1. **Per-folder maps scaled better than one central map.** A single
   documentation map in `README.md` would have grown with every file. Instead,
   each folder carries a short map (a `README.md`, or an `__init__.py`
   docstring) with one line per file, and the root `CLAUDE.md` only maps areas.
   An agent reads the root map, then one area map, then the files it names.
   → Candidate for the template: per-folder maps, with the root map listing
   areas only.

2. **Code structure needed enforcement too, not only documentation.** Long
   functions had to be split, and folder maps fell behind the code until they
   were completed in a dedicated pass.
   A test (`test_code_maps.py`) now fails on files over 400 lines, unmapped
   files, and modules without docstrings, and it runs with the normal test
   suite, so it cannot be skipped.
   → Candidate for `check_docs.py` (or a sibling checker): file-size limit,
   "every file is on its folder's map", and "every module has a docstring".

3. **The template's file set was not adopted whole.** The project used a
   single `CLAUDE.md` with a short status section instead of `AGENTS.md`,
   `CURRENT_VERSION.md` and a handoff file, and per-milestone "as built"
   records in `design/milestones/` instead of `CURRENT_VERSION.md`.
   → Open question: whether the template is too heavy to start with, and
   whether "as built" milestone records should replace or feed
   `CURRENT_VERSION.md`.

## 2026-09-19 — Azuki rebuild, first use of the template

1. **The whole foundation repository was copied into the project**, so
   `AGENTS.md`, `CLAUDE.md`, and `.claude/` sat one level too deep and would
   never load, and a second constitution copy and a second `LESSONS.md`
   appeared inside the project. The README said "copy everything in
   `project-template/`", which reads as "copy the folder".
   → README now says copy the contents only, lists what must not be copied,
   and explains that the rule files must be at the folder Claude Code opens.
   Candidate next step: a `new_project` script so copying is not manual.

2. **The project folder was named with a version** (`azuki_v0.0.1`), which
   leads to versioning by copying folders.
   → README: name the folder after the project; versions live in
   `CURRENT_VERSION.md` and git tags.

3. **The path check rejected a planned file.** A next action named
   `docs/design/azuki-v0.1.md`, which does not exist until the action is done.
   → For now, name the folder in next actions. Open question: whether the
   checker should skip `CURRENT_WORKING_STATUS.md` next actions.

4. **Git warned about LF → CRLF on every file** at the first commit on Windows.
   Harmless, but noisy and a source of whole-file diffs across machines.
   → Added `.gitattributes` (`* text=auto eol=lf`) to this repository and to
   the template.

## 2026-09-19 — Azuki, first documentation review

Azuki was a companion-chatbot prototype whose code and docs an agent produced
in minutes. Reviewing its documentation structure (not its code) found:

1. **Rules existed twice.** `.cursor/rules/` restated the constitution in other
   words. Editing one would silently leave the other stale.
   → One always-loaded rule file (`AGENTS.md`); a summary names which source
   wins a conflict; other tools get a pointer, never a copy.

2. **Implementation status had two homes.** Module READMEs said "implemented"
   and "placeholder only" while `CURRENT_VERSION.md` also tracked status; the
   rules even told agents to update both.
   → Status lives only in `CURRENT_VERSION.md`. `check_docs.py` rejects status
   words in module READMEs.

3. **A test-coverage list was duplicated** in `docs/testing.md` and
   `CURRENT_VERSION.md`.
   → `docs/testing.md` owns how to verify, never results or coverage.

4. **Dangling pointer.** `docs/design/` was referenced in four places but did
   not exist.
   → `check_docs.py` checks that mentioned paths exist.

5. **The handoff file started accumulating** verification entries.
   → Latest verification only; a line cap enforced by `check_docs.py`.

6. **The rules only loaded in one tool.** They lived in `.cursor/rules/`, so
   Claude Code sessions never saw them unless told to.
   → `AGENTS.md` as the entry point, with `CLAUDE.md` importing it.

7. **The "not a changelog" rule assumed git, but the folder had no git.**
   → New projects run `git init` on day one.

8. **The constitution mixed general and project rules** in 632 lines, and
   described a system far larger than the code, so many rules were visibly
   unmet.
   → General constitution installed once per machine; project rules stay in
   `AGENTS.md`; every rule labeled MUST (true now) or TARGET (direction).

9. **A root file was missing from the documentation map** (`persona.txt`),
   found by running the first version of `check_docs.py` against a copy of
   Azuki.
   → The map check covers every root-level document.
