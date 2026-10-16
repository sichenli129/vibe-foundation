# Architecture

Module index, dependency direction, and system flows. Stable structure only:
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

| Module | Layer | Responsibility | README |
| --- | --- | --- | --- |
| {{name}} | {{domain / application / adapter / channel / bootstrap}} | {{one line}} | `{{path}}/README.md` |

## Flows

{{Describe the main request path step by step, naming modules, not internals.}}

## Data roots

| Data | Location | Owner |
| --- | --- | --- |
| {{e.g. conversation database}} | `{{path}}` | {{module}} |
