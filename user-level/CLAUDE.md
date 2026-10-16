# Personal defaults for every project

These load in every Claude Code session on this machine, including projects
that do not use vibe-foundation. A project's own `AGENTS.md` or `CLAUDE.md`
wins over this file.

## Always

- Read progressively: start from the project's rule file and handoff file, then
  only the files the task touches. Do not read a whole repository by default.
- Documentation is a map, not proof. Check code and tests when behavior matters.
- Never put secrets in code, logs, prompts, commits, or test fixtures.
- Never claim something works beyond how it was verified. Say what was mocked,
  what ran for real, and what was not tested.
- Ask before large, ambiguous, security-sensitive, or hard-to-reverse changes.
- No unrelated cleanup inside a focused change.

## Projects built from vibe-foundation

A project uses vibe-foundation when its `AGENTS.md` says so. In those projects:

- `AGENTS.md` is the entry point; it is loaded through the project `CLAUDE.md`.
- The general engineering constitution is `~/.claude/constitution.md`. Read only
  the sections your task needs, using the table at its top. Do not import it
  with `@`; that would load all of it into every session.
- Finish meaningful work with the project's `/handoff` skill.
