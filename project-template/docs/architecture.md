# Architecture

Dependency direction, system flows, and data roots. Stable structure only:
status lives in `../CURRENT_VERSION.md`, module details in each module README.

## Style

{{e.g. Modular monolith using ports and adapters, one process.}}

## Dependency direction

```text
channels / UI ──> application ──> domain contracts
                                   ^
                  adapters implement these contracts
```

Composition root: `{{path}}`. It is the only place that builds concrete
implementations.

## Modules

The module list, with each module's layer and responsibility, lives in the
README of the directory that holds the modules ({{e.g. `src/<package>/README.md`}}).
Each module's contract lives in its own README.

## Flows

{{Describe the main request path step by step, naming modules, not internals.}}

## Data roots

| Data | Location | Owner |
| --- | --- | --- |
| {{e.g. conversation database}} | `{{path}}` | {{module}} |
