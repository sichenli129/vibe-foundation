# Lessons

Each entry: what went wrong, where, and the rule or check it produced. Newest
first. This log is the evidence behind the rules; a rule without a lesson is
a guess.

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
