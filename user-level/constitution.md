# Engineering Constitution for Long-Lived Agent-Built Projects

Version: 1.1.0 (2026-12-09)
Installed at `~/.claude/constitution.md`. Source of truth: the `vibe-foundation`
repository. Do not edit the installed copy; change the source and reinstall.

## How to use this file

Do not read it end to end by default. Read the sections your task touches:

| Task | Read |
| --- | --- |
| Any code change | §1, §12 |
| New module, capability, or package | §1–§5, §15 |
| Cross-module or architectural change | the whole file |
| Persistence, configuration, or secrets | §8 |
| LLM prompts, memory, retrieval, tools | §9 |
| Concurrency, webhooks, background work | §10 |
| Tests | §11 |
| Documentation or handoff | §12, §13 |

Every rule is labeled:

- **MUST**: true from the first commit. Never break it. If a task seems to
  require breaking it, stop and ask the user.
- **TARGET**: the direction to grow toward. Move code toward it when you touch
  the relevant area; do not rewrite unrelated code to satisfy it. A project may
  promote a TARGET to MUST in its own `AGENTS.md`.

The project's `AGENTS.md` wins over this file for that project only.

## Purpose

The goal is not many small files or a pretty tree. The goal is:

> A modular, capability-oriented system with explicit contracts, one-way
> dependencies, isolated ownership, graceful degradation, and replaceable
> implementations, documented so that a fresh agent can work locally.

Each capability is a Lego brick: it can be disabled, replaced, tested, or
removed without unexpectedly damaging unrelated bricks.

---

## 1. Core principles

1. **MUST — High cohesion.** A module owns one responsibility. Code that
   changes for the same reason lives together.
2. **MUST — Loose coupling.** Modules know as little as possible about each
   other. A channel knows how to submit a message and get a reply, not how
   prompts, storage, or the model provider work.
3. **MUST — Explicit contracts.** Cross-boundary communication uses small
   public interfaces, typed models, or typed events. Never reach into another
   module's private code or data.
4. **MUST — One-way dependencies.** Dependencies point inward:

   ```text
   channels / UI ──> application services ──> domain contracts
                                               ^
                        external adapters implement these contracts
   ```

   Domain and application code never import vendor SDKs, web frameworks,
   databases, or OS-specific code.
5. **MUST — One composition root.** Concrete implementations are chosen and
   connected in one place. Vendor clients are not constructed throughout the
   codebase.
6. **MUST — Import safety.** Importing a module never starts threads or
   processes, opens network connections, creates or migrates databases, starts
   servers, reads unrelated user data, or mutates global state.
7. **TARGET — Graceful degradation.** An optional capability failing does not
   crash unrelated capabilities.
8. **MUST — Fail closed for security.** Missing authorization, uncertain
   identity, missing approval, or invalid scope denies the protected operation.
   Graceful degradation never bypasses security.
9. **MUST — Data ownership.** Every persistent record has an owner. **TARGET:**
   every store also has scope, retention, and deletion rules.
10. **MUST — Testable without real services.** Business rules are testable
    without real API calls, real accounts, network access, or real user data.

## 2. Minimal kernel vs optional capabilities

**TARGET.** Identify the smallest set of modules the program cannot run
without (configuration, core models, orchestration, one adapter per required
contract, one entry point, error handling). Everything else is an optional
capability.

Optional capabilities provide a disabled/null implementation where absence is
meaningful, so the rest of the program talks to the contract instead of
branching on whether the capability exists:

```text
Retriever
  ├── VectorRetriever
  └── DisabledRetriever  -> returns nothing
```

Removing an optional capability should mean removing one registration, not
surgery across the codebase.

## 3. Capability checklist

**TARGET** for every optional capability; **MUST** for items 1–4 and 11.

1. One documented responsibility.
2. A small public interface.
3. Private implementation details.
4. No work performed on import.
5. Enabled or disabled through validated configuration.
6. Missing credentials disable it cleanly (optional) or fail startup with a
   focused error (required).
7. A null/fallback implementation where absence is meaningful.
8. Owns its vendor dependencies and translation logic.
9. Owns focused unit and contract tests.
10. Catches and translates expected failures at its boundary.
11. Receives only the secrets it needs.
12. Never reads another capability's private files or tables.
13. Persistent data has an explicit schema and migration owner.
14. Replaceable through the composition root.
15. A capability-absent boot test proves the rest still runs.
16. Its README says how to enable, disable, replace, and remove it.
17. Reports health without destructive operations.

Dangerous capabilities (shell execution, computer control, payments, sending
messages as the user) additionally **MUST** have explicit user approval, least
privilege, narrow scopes, audit logs, timeouts, cancellation, and fail-closed
behavior, with no unattended expansion of authority.

## 4. Files and packages

**MUST.** Do not equate modularity with tiny files.

Create a new file or package when the code has a different reason to change,
talks to a separate external system, has its own lifecycle or failure
boundary, owns different data or permissions, can be tested independently, or
is likely to get another implementation.

Keep code together when the pieces always change together, splitting would
create circular imports, the new file would only forward calls, or separation
would make the flow harder to follow.

Each package exposes a deliberate public surface. Other packages never import
underscore-prefixed or vendor-specific internals.

No dumping grounds: `utils`, `helpers`, `common`, or an ever-growing `core`.
Name shared modules after the responsibility they serve.

A source file over 300 lines (`MAX_SOURCE_LINES` in `tools/check_docs.py`)
means responsibilities have piled up. Split it by responsibility using the
rules above, never by line count alone. Generated files may be exempted in the
checker settings.

## 5. Dependency layers

**TARGET** as a layout; **MUST** as a dependency direction (§1.4).

- **Domain:** stable concepts and pure rules (messages, identities, requests),
  plus the interfaces application services need. Imports nothing external.
- **Application:** use cases (process a turn, build authorized context, run an
  approved tool). Depends on domain contracts only.
- **Adapters:** implement contracts for vendors, databases, file systems,
  transports. Vendor payload shapes never leak inward.
- **Channels / presentation:** translate external input into application
  commands and replies back out. They never assemble prompts or query storage.
- **Bootstrap:** loads configuration, builds adapters, registers enabled
  capabilities, starts lifecycles. The only layer that knows the whole graph.

## 6. Cross-capability communication

**MUST.** Prefer, in order:

1. A direct call through a narrow interface, when synchronous with one owner.
2. A typed internal event, when several independent capabilities may react.
3. A durable queue, when work must survive a crash or run asynchronously.

Never: import another capability's internals, use shared mutable globals as a
message bus, read another capability's private storage, or pass untyped
dictionaries with undocumented required fields.

Events describe what happened. Producers do not depend on which consumers exist.

## 7. Failure and runtime isolation

Separate files give organizational isolation, not runtime isolation.

1. **MUST — Code boundaries:** interfaces, narrow imports, independent tests.
2. **MUST — Error boundaries:** catch expected errors at channel, provider,
   scheduler, and capability boundaries and translate them into typed failures.
   No broad exception swallowing inside business logic.
3. **TARGET — Lifecycle boundaries:** background capabilities have explicit
   start, stop, and health. Startup reports ready, degraded, disabled, failed.
4. **TARGET — Process boundaries:** move dangerous, unstable, heavy, or
   platform-specific work into separate processes when a real failure,
   security, or scaling reason exists. Start as a modular monolith; do not
   build microservices for appearance.

## 8. Configuration, secrets, and data

- **MUST:** Non-secret configuration is parsed once into validated typed
  objects. Raw configuration dictionaries are not passed around.
- **MUST:** Secrets live in a gitignored local file or environment variables,
  with a committed example file documenting the schema. Secrets are never
  logged, returned, embedded in prompts, committed, or copied into fixtures.
  Each module receives only the secret values it needs.
- **MUST:** Runtime data lives under an explicit data root, excluded from
  source control when private. Never beside source files for convenience.
- **TARGET:** Every store has schema/version ownership, atomic writes or
  transactions, migration, backup/export, deletion, and tests on synthetic data.

## 9. LLM application boundaries

Applies to projects that call language models.

- **MUST:** Model output is untrusted input. It never becomes trusted memory,
  executes code, or triggers side effects without validation or approval.
- **MUST:** Secrets and other users' data never enter prompts.
- **MUST:** Authorization and identity filtering happen before retrieval. One
  user or project never queries another's private index.
- **MUST:** Prompt and context assembly is pure: it does not write data, send
  messages, or start background work.
- **TARGET:** Keep distinct: recent context, user-provided facts, agent
  memory, retrieved external knowledge, tool traces, and generated prose.
  Memories carry provenance, scope, timestamps, and confidence. Conflicts are
  represented, not silently overwritten. Users can inspect, correct, export,
  and delete their memory.
- **TARGET:** Model-provider calls go through one adapter contract so the
  provider and model can be swapped and faked in tests.

## 10. Concurrency and side effects

- **MUST:** Side effects happen only through explicit adapters.
- **TARGET:** External events may arrive duplicated or concurrently. Give them
  idempotency keys, serialize state-changing work per conversation or entity,
  make durable changes transactional, and do not hold locks across slow
  network calls without a stated reason.
- **TARGET:** Decide explicitly what happens when generation succeeds but
  delivery fails. Background work never corrupts or delays foreground work.

## 11. Testing

- **MUST:** Every change is verified at the narrowest useful level. The
  default test command spends no money and touches no real accounts.
- **MUST:** Live tests against real accounts or networks are kept separate and
  labeled. A mock never counts as field proof.
- **TARGET:** Cover these kinds as the project grows:
  - Unit: domain rules, parsing, validation, context assembly, policies.
  - Contract: every implementation of an interface passes the same suite.
  - Integration: persistence, migrations, webhook verification, registration.
  - Boot/degradation: the app boots with each optional capability disabled.
  - Security: cross-user isolation, path traversal, fail-closed gates,
    secrets absent from prompts and logs.

## 12. Documentation system

This is what lets a fresh agent work without reading everything. **MUST**
unless noted.

### One home per fact

| File | Owns | Never contains |
| --- | --- | --- |
| `AGENTS.md` (loaded via `CLAUDE.md`) | Project rules, session procedure, doc triggers | Status, package tree, rationale essays |
| `README.md` | Blueprint and the navigation map (each top-level directory, its job, its README) plus the documentation map | Setup steps, feature inventories, module internals |
| `CURRENT_VERSION.md` | All implementation status and limitations | Plans, session notes |
| `CURRENT_WORKING_STATUS.md` | Handoff: goal, work in progress, blockers, latest verification, next actions | History, feature lists, architecture |
| `docs/README.md` | Map of `docs/` | Content of the documents it lists |
| `docs/architecture.md` | Dependency direction, system flows, data roots | Status, module internals, the module list |
| `docs/operations.md` | Setup, run commands, scheduled jobs | Results, module internals |
| `docs/testing.md` | How to verify work, test commands | Per-module test details, results |
| `docs/design/` | How a capability should work, before and during building | Whether it works |
| `docs/decisions/` | Hard-to-reverse choices and why (ADRs) | Ordinary fixes |
| Area `README.md` (every top-level directory) | What that directory is for and what each file or subdirectory in it does | Implementation status, other areas' details |
| Module `README.md` (every module) | That module's contract, owned data, failure behavior, how to disable/remove | Implementation status, other modules' internals |
| README of the directory holding the modules | The module list: each module's layer and responsibility | Module internals |
| `templates/` | Blank forms for the documents above | Real content |

Rules:

- Other files link to the owner; they never copy changing facts.
- A short file that summarizes a longer one names which one wins a conflict.
- A new top-level directory or document is added to the maps in `README.md`,
  and a new `docs/` entry to `docs/README.md`,
  in the same change.
- Status uses four honest levels: implemented and tested; implemented but not
  field-tested; designed or stubbed only; proposed only.
- `CURRENT_WORKING_STATUS.md` keeps only the latest verification. History
  lives in git; the project uses git from its first day.
- Documentation is a map, not proof. When exact behavior matters, read the
  code and tests.

### Progressive reading

- Start from `AGENTS.md` (already loaded) and `CURRENT_WORKING_STATUS.md`.
- Navigate, do not survey: the root `README.md` map → the one area `README.md`
  the task touches → the exact files. Open another area's README only when the
  change crosses into it.
- Planning and status questions are normally answered from documentation.
  Do not read the source tree to repeat what docs already say.
- Before changing code, read the owning module README, the exact files you will
  change, their contracts, and their focused tests.
- Search for call sites before opening more files. Read outward only when
  evidence shows the change crosses a boundary.
- Do not load every README, design, or decision by default.

## 13. Workflow

**Before coding:** read the handoff and the relevant sections here; inspect
the target module and its tests; identify the owner of every file and datum
involved; state whether a public contract changes; prefer an existing
extension point over new branching; ask the user about large, ambiguous,
security-sensitive, or hard-to-reverse decisions.

**While coding:** keep the composition root thin; keep vendor payloads at
adapter boundaries; add no import-time side effects or new mutable globals;
handle errors at the right boundary, not everywhere; add or update focused
tests; do no unrelated cleanup.

**After coding:** run focused tests, then the broader suite; check degraded
behavior of optional capabilities; confirm no secret or private data entered
source control; apply the documentation triggers in `AGENTS.md`; run the doc
checker; report limitations and field-test status honestly. No documentation
churn for edits that change no documented behavior or status.

## 14. Warning signs

Stop and reconsider when:

- A channel imports a storage implementation.
- Orchestration code repeatedly checks `if platform == ...`.
- Adding one capability requires edits across many unrelated packages.
- A module reads the whole secrets object.
- Importing a package starts a daemon or opens a connection.
- Tests need production accounts or real user data.
- Two capabilities write the same private file.
- `except Exception: pass` hides a failure.
- A global registry is mutated from many modules.
- A file grows because unrelated responsibilities pile up in it.
- A folder has many modules but no stated public contract.
- Configuration is read as nested dictionaries everywhere.
- Removing an optional capability breaks imports in the kernel.
- Generated prose, tool traces, and factual memory share one store.
- A document claims something works when it is only designed or mock-tested.
- The same list appears in two documents.

## 15. Definition of done for a capability

A capability is done when:

- Its responsibility and public contract are documented in its README.
- Its dependency direction follows §1.4.
- Its configuration and secrets are validated and scoped.
- Its expected failures are bounded and observable.
- Its disabled and missing-service behavior is defined.
- Its persistent data has an owner and a deletion path.
- Its unit and relevant integration tests pass.
- The rest of the program boots without it, if it is optional.
- `CURRENT_VERSION.md` states its real verification level.
- A future agent can find where to debug, replace, disable, and remove it.

## Final rule

Optimize for local reasoning: when a bug appears, a maintainer can identify
the owning capability, inspect a small contract boundary, run focused tests,
and repair or disable that capability without understanding the whole system.
